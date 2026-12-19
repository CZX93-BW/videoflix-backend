"""Manage video categories and private source uploads in Django Admin."""

from functools import partial

from django import forms
from django.contrib import admin, messages
from django.db import transaction

from video_app.maintenance import enqueue_video_cleanup, requeue_conversion
from video_app.models import Category, Video, VideoStatus
from video_app.tasks import schedule_conversion
from video_app.validation import validate_video_upload


class VideoAdminForm(forms.ModelForm):
    """Validate the first source without displaying a storage URL."""

    source = forms.FileField(
        label="MP4 source",
        widget=forms.FileInput(attrs={"accept": ".mp4"}),
    )

    class Meta:
        """Expose the editable video fields and the MP4 upload in Admin."""

        model = Video
        fields = ("category", "title", "description", "source")

    def __init__(self, *args, **kwargs):
        """Preserve an attached source by disabling its upload field."""
        super().__init__(*args, **kwargs)
        source = self.fields["source"]
        if self.instance.video_file:
            source.disabled = True
            source.required = False
            source.help_text = "An MP4 source is already stored."

    def clean_source(self):
        """Check the uploaded file before creating a storage entry."""
        upload = self.cleaned_data["source"]
        if upload:
            validate_video_upload(upload)
        return upload


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Manage categories by their names."""

    search_fields = ("name",)


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    """Manage video metadata and attach a single validated source."""

    form = VideoAdminForm
    fields = ("category", "title", "description", "source", "status")
    readonly_fields = ("status",)
    list_display = ("title", "category", "status", "created_at")
    list_filter = ("category", "status")
    search_fields = ("title",)
    list_select_related = ("category",)
    actions = ("retry_conversions",)

    def get_actions(self, request):
        """Use single-video deletion so Django locks the confirmed record."""
        actions = super().get_actions(request)
        actions.pop("delete_selected", None)
        return actions

    @admin.action(
        description="Retry selected video conversions", permissions=["change"]
    )
    def retry_conversions(self, request, queryset):
        """Request one new conversion for each eligible video."""
        video_ids = list(queryset.values_list("pk", flat=True))
        count = sum(requeue_conversion(video_id) for video_id in video_ids)
        self.message_user(
            request,
            f"Requested {count} conversion(s). Skipped {len(video_ids) - count}.",
            level=messages.SUCCESS if count else messages.WARNING,
        )

    def get_queryset(self, request):
        """Prevent concurrent edits or deletes from racing source attachment."""
        queryset = super().get_queryset(request)
        change_or_delete = ("video_app_video_change", "video_app_video_delete")
        if (
            request.method == "POST"
            and request.resolver_match.url_name in change_or_delete
        ):
            return queryset.select_for_update()
        return queryset

    def save_model(self, request, obj, form, change):
        """Attach the validated source after the video has a database ID."""
        super().save_model(request, obj, form, change)
        upload = form.cleaned_data["source"]
        if upload:
            obj.video_file.save(upload.name, upload, save=False)
        try:
            if upload:
                obj.save(update_fields=("video_file",))
            if obj.video_file and obj.processing_id is None:
                schedule_conversion(obj.pk)
        except Exception:
            if upload:
                obj.video_file.delete(save=False)
            raise

    def has_delete_permission(self, request, obj=None):
        """Keep videos that a worker has already claimed available to it."""
        if obj and obj.status == VideoStatus.PROCESSING:
            return False
        return super().has_delete_permission(request, obj)

    def delete_model(self, request, obj):
        """Delete the record before scheduling removal of its files."""
        generation = str(obj.processing_id) if obj.processing_id else None
        cleanup = partial(enqueue_video_cleanup, obj.pk, generation)
        super().delete_model(request, obj)
        transaction.on_commit(cleanup, robust=True)
