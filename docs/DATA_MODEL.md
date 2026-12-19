# Data model

PostgreSQL stores user accounts, video metadata and the category assigned to each video. The worker stores playable files on disk.

[README](../README.md#project-documentation) · [Architecture](ARCHITECTURE.md) · [Video processing](VIDEO_PROCESSING.md)

## Table of Contents

- [Entities and relationships](#entities-and-relationships)
- [Constraints and ordering](#constraints-and-ordering)
- [Admin editing and lifecycle](#admin-editing-and-lifecycle)
- [Stored and temporary data](#stored-and-temporary-data)

## Entities and relationships

| Entity | Important fields | Relationship or purpose |
| --- | --- | --- |
| [User](../auth_app/models.py) | Django account fields, email, password hash, active flag | Email identifies viewers in the API. The internal username identifies the account in Django Admin. |
| [Category](../video_app/models.py) | `name` | One category can contain many videos. Each video has one category. |
| [Video](../video_app/models.py) | `category`, `title`, `description`, `video_file`, `thumbnail`, `status`, `processing_id`, `created_at`, `updated_at` | Holds metadata, file references and the current processing state. |
| Simple JWT records | Outstanding and blacklisted refresh tokens | Support refresh-token tracking and revocation for the account API. |

## Constraints and ordering

The database enforces case-insensitive email uniqueness using `Lower(email)`. Category names are unique and nonempty. The category relationship uses `PROTECT`, so a category with videos cannot be deleted. Video titles must be nonempty and status must be one of `pending`, `processing`, `ready` or `failed`.

The catalogue exposes ready videos by descending `created_at`, with descending ID as the tie-breaker. It serializes `id`, `created_at`, `title`, `description`, `thumbnail_url` and the category name. See the [video list contract](API_REFERENCE.md#video-list).

## Admin editing and lifecycle

The admin accepts title, description, category and a validated MP4. Once attached, the source is read-only. The worker advances the status and sets the thumbnail. `processing_id` identifies the generation a worker may claim and publish. Individual deletion removes the database row and schedules file cleanup after commit. A video being processed is protected from deletion.

## Stored and temporary data

| Data | Location |
| --- | --- |
| Source MP4 | `protected_media/videos/<id>/original.mp4` |
| Published HLS files | `protected_media/videos/<id>/<resolution>/` |
| In-progress conversion | `protected_media/videos/<id>/.processing-<generation>/` |
| Public JPEG thumbnail | `media/thumbnails/<id>.jpg` |
| Cached catalogue metadata | Redis DB 1 in the default configuration |

File paths are derived from the video ID. FFprobe uses a temporary copy when the upload lacks a temporary filesystem path. A failed conversion removes incomplete output and keeps the original available for retry. For the planned constraints and changes, see the [data model plan](../plan/03_DATENMODELL.plan.md).
