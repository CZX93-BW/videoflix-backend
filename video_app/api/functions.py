"""Prepare request-specific fields for catalogue responses."""


def add_thumbnail_origin(request, entry):
    """Build the public URL for this request without changing cached data."""
    url = entry["thumbnail_url"]
    return {**entry, "thumbnail_url": request.build_absolute_uri(url) if url else None}
