# Video processing and HLS

A validated MP4 uploaded in Django Admin becomes one JPEG thumbnail and three HLS video-on-demand variants. The catalogue exposes the video after publication completes.

[README](../README.md#project-documentation) · [Background tasks](BACKGROUND_TASKS.md) · [API reference](API_REFERENCE.md#hls-playback)

## Table of Contents

- [Upload and validation](#upload-and-validation)
- [FFmpeg output](#ffmpeg-output)
- [Publication and playback](#publication-and-playback)
- [Retry and deletion](#retry-and-deletion)
- [Verification](#verification)

## Upload and validation

Create a category in Admin, then add a video with a title, description and MP4 source. The form validates the filename extension, upload size and FFprobe metadata. FFprobe must find a supported MP4 container, a playable video stream and a valid duration. The minimum visible height is 1080 pixels after rotation.

| Limit | Value |
| --- | --- |
| Upload size | 250 MiB |
| Video duration | Five minutes |
| FFprobe per invocation | 15 seconds |
| FFmpeg per HLS variant | 240 seconds |
| FFmpeg per thumbnail attempt | 30 seconds |

The source is attached after the video gets a database ID. The saved source is read-only in Admin. FFmpeg and FFprobe come with the course backend image. See [upload validation](../video_app/validation.py) and the [admin form](../video_app/admin.py).

## FFmpeg output

The worker reads the local MP4, creates H.264 video at heights 480, 720 and 1080, and encodes the first audio stream to AAC when present. HLS uses MPEG-TS segments with a six-second target duration and an `index.m3u8` playlist per variant. A JPEG thumbnail is sampled near the start, with a fallback to the first frame.

Conversion writes to a directory named for the processing attempt under `protected_media/`. The worker checks that each playlist ends, references only numbered local segments and points to nonempty files before publishing it. See [conversion](../video_app/conversion.py) and [storage paths](DATA_MODEL.md#stored-and-temporary-data).

## Publication and playback

| Status | Operator or viewer sees |
| --- | --- |
| `Pending` | Source stored and conversion waiting to be claimed |
| `Processing` | Worker claimed the attempt and is generating or publishing files |
| `Ready` | All variants and the thumbnail were published. The video is listed. |
| `Failed` | The admin can inspect the job and retry an eligible video |

The worker checks the processing ID under a row lock before publication. HLS stays under private storage and the JPEG is published under `media/thumbnails/`. Django checks the access cookie, ready status, allowed resolution and segment filename before streaming the requested output. The playlist rewrites verified segment names to match the trailing-slash API route. See [publication](../video_app/outputs.py) and [streaming](../video_app/streaming.py).

## Retry and deletion

Use **Retry selected video conversions** for a failed video or a pending one whose previous job has ended or disappeared. Saving a pending video with a source and no processing ID also schedules the first job. Wait for a processing video to finish before deleting it. An individual delete schedules removal of the source, variants and thumbnail after the database commit.

## Verification

The integration run uploaded a synthetic MP4 through Admin and processed it with a real RQ worker and FFmpeg. The course player loaded all three resolutions through Nginx. Separate tests check invalid uploads, incomplete outputs, timeout handling, job recovery and private file access. See the [video tests](../video_app/tests/), [recorded results](TESTING.md#recorded-results) and [video plan](../plan/07_VIDEO_HLS.plan.md).
