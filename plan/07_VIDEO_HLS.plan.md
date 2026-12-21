# Video conversion and HLS

[Planning overview](00_START.plan.md)

## Upload and file layout

P05b uses FFprobe to check the MP4 container, video track, duration, and visible height. The minimum visible height after rotation is 1080 pixels. Different aspect ratios, odd dimensions, and videos without audio are allowed. Generate the target heights without upscaling.

The local submission allows up to 250 MiB per file, five minutes of video, and 15 seconds per FFprobe call. The Nginx limit of 2G comes from the Docker template. The Admin form checks each upload before saving it and displays FFprobe validation errors on the upload field.

```text
protected_media/videos/<id>/original.mp4
protected_media/videos/<id>/480p/index.m3u8
protected_media/videos/<id>/480p/000.ts
protected_media/videos/<id>/720p/...
protected_media/videos/<id>/1080p/...
media/thumbnails/<id>.jpg
```

Protected storage lives outside `MEDIA_ROOT` at `/app/protected_media` on the existing bind mount. Use private working directories for temporary output and derive paths independently of the original filenames. Save an upload only after validation succeeds.

P06b queues an RQ job after the database commit. The worker claims a pending source once and writes output to its own working directory. During publication it checks the processing ID under a database lock. It moves the three HLS directories and the JPEG before marking the record `Ready`. Admin blocks deletion while the video is `Processing`.

## Conversion

| Property | Decision |
| --- | --- |
| Video | H.264 / libx264 |
| Audio | AAC when an audio stream is present |
| Target heights | 480, 720, and 1080 pixels |
| Scaling | Preserve aspect ratio and use even dimensions |
| Segment duration | Target six seconds and align keyframes |
| Segment type | MPEG-TS |
| Playlist | VOD, `index.m3u8`, all segments, `ENDLIST` |
| Segment names | `%03d.ts`, including `000.ts`, `001.ts`, and longer digit sequences |
| Thumbnail | JPEG at 10% of the video duration |

P06a generates the three resolutions in sequence. FFmpeg receives an argument list and reads local MP4 files. It scales the first video track and encodes the first available audio track as AAC. Request a keyframe every six seconds to align segment boundaries across resolutions as closely as possible. Check filenames and referenced segments after writing the output.

For clips up to one second long, create a one-second HLS video track at ten frames per second. This avoids MPEG-TS segments with too few frames to be reliably detected. Use the first frame if the selected thumbnail position yields no image. Allow 240 seconds per resolution and 30 seconds per JPEG attempt. The 15-second source check still leaves the total budget below the planned 900-second RQ timeout. Remove partial results from the working directory after a failed run.

## Workflow and failure cases

- Transition from `Pending` to `Processing`. Give each job a unique processing generation to prevent duplicate jobs from overwriting the same output in parallel.
- Validate the source and generate three resolutions and a thumbnail. The manifest contains only expected local segment references. The API segment route uses `000.ts/`.
- Before publication, validate that all playlists and referenced segments exist, the MIME types match, the playlists have an end marker, and the thumbnail is available.
- Mark the video `Ready` and invalidate the cache after successful publication. Remove temporary artifacts after errors and serve the output only after a successful retry.
- On deletion through Admin, the row lock determines whether the worker has already claimed the job. The worker skips a pending record that was deleted first.
- After commit, the cleanup job removes the private video directory and its thumbnails by video ID. The job acts only on files associated with that video.

## Streaming

Check the JWT before each manifest or segment request. Serve only ready videos at allowed resolutions. Segment filenames must contain a numeric ID followed by `.ts`. Resolve each path within the permitted video directory and account for symlinks. Use a streaming response for file delivery as specified in the plan. The manifest route ends with `index.m3u8`, and the segment route has a trailing slash. Keep video files behind authenticated routes and outside public `/media/`. HLS.js includes the browser cookies. Verify playback, quality switching, seeking, and fullscreen in the browser.

## References and study

- [FFmpeg HLS](https://ffmpeg.org/ffmpeg-formats.html#hls-2)
- [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html)
- [FFprobe](https://ffmpeg.org/ffprobe.html)

Use a short synthetic test video to understand scaling, GOP and keyframes, HLS segmentation, VOD, and error codes. Commit media only when its use is permitted.
