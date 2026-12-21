# Data model

[Planning overview](00_START.plan.md)

## User (auth_app)

Use a custom model based on `AbstractUser` from the first migration. Set `AUTH_USER_MODEL` before applying that migration.

| Field | Purpose |
| --- | --- |
| id | Primary key |
| username | Unique internal username used by the entrypoint and Admin |
| email | Unique, normalized email used for login |
| password | Django password hash |
| is_active | `False` on registration and `True` after activation |
| is_staff / is_superuser | Admin permissions |
| date_joined / last_login | Standard Django fields |

Email validation and the database constraint must treat letter case consistently, including during concurrent registrations. Regular users receive a unique internal username. How it is generated is an implementation detail. The manager must support `create_superuser(username=..., email=..., password=...)`. Verify the Django Admin login separately from the public email login. Store passwords using Django's password hashing.

## Category (video_app)

| Field | Type |
| --- | --- |
| id | Primary key |
| name | Unique, nonempty name |

## Video (video_app)

| Field | Type or purpose |
| --- | --- |
| id | Primary key |
| category | Foreign key to `Category` |
| title | Nonempty title |
| description | Description |
| video_file | MP4 source in protected storage |
| thumbnail | Public JPEG generated during processing |
| status | `pending`, `processing`, `ready`, or `failed` |
| processing_id | UUID of the current attempt, empty before the first job |
| created_at | Creation timestamp |
| updated_at | Last update timestamp |

Each video belongs to one category. A category can have many videos. `PROTECT` prevents administrators from accidentally deleting a category in use. Build HLS paths from the video ID and an allowed resolution. Store segments on disk. The processing ID distinguishes the current job from older jobs. Failure details go to the worker log.

## States

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> processing
  processing --> ready
  processing --> pending: automatic retry
  pending --> failed: enqueue failure
  processing --> failed
  failed --> pending: retry conversion
```

Only ready videos appear in the catalogue or stream through the API. Failed conversions leave partial output inaccessible. The default order is `-created_at`, followed by descending primary key for equal timestamps.

## Implementation in P05a

The initial migration creates categories and video metadata. Database constraints enforce unique, nonempty category names, nonempty video titles, and allowed status values. The initial state is `Pending`. P05b adds the file fields and storage paths for the source and thumbnail.

## Implementation in P05b

The source uses protected storage. The generated thumbnail uses public media storage. Both paths use the saved video's ID. Existing records receive empty file fields. The thumbnail is read-only in the form. Since P05c, Admin accepts one validated MP4 when creating a video or attaching its missing source. The video ID is assigned before writing the file. P06 generates the thumbnail.
