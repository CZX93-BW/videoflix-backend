# Videoflix – Planning overview

Status as of 19 December 2026 · P09 complete. The fresh Docker build on Windows is confirmed.

This backend is the final project in the Developer Akademie backend course. The supplied frontend runs separately and remains unchanged. The submission is a GitHub link to the backend for local review.

## Schedule

- Start: 7 December 2026, with limited availability on the first day.
- Target: finish as early as possible, by 24 December 2026 at the latest.
- Official deadline: 5 January 2027.
- Planning estimate: seven hours a day. The 126 hours represent the theoretical maximum for 18 full days. The available time is lower.
- Target milestones: complete the features by 18 December and be ready for acceptance by 21 December, with the remaining days as a buffer.

## Documents

| Plan | Contents |
| --- | --- |
| [01](01_ANFORDERUNGEN.plan.md) | Requirements and project scope |
| [02](02_ARCHITEKTUR.plan.md) | Components and responsibilities |
| [03](03_DATENMODELL.plan.md) | Models and data integrity |
| [04](04_API_VERTRAG.plan.md) | Endpoints and responses |
| [05](05_AUTHENTIFIZIERUNG.plan.md) | Security and account lifecycle |
| [06](06_EMAIL.plan.md) | Activation and password reset |
| [07](07_VIDEO_HLS.plan.md) | Upload, conversion, and streaming |
| [08](08_REDIS_RQ.plan.md) | Cache and background jobs |
| [09](09_TESTPLAN.plan.md) | Tests and quality checks |
| [10](10_DOCKER.plan.md) | Supplied Docker setup |
| [11](11_ARBEITSPAKETE.plan.md) | Sequence, estimates, and scope of work packages |
| [12](12_ABNAHME.plan.md) | Acceptance and documentation |

## Sources and progress

- The course checklist and API documentation provided on 7 December 2026 define the submission requirements.
- Static review of the [supplied frontend](https://github.com/Developer-Akademie-Backendkurs/project.Videoflix/tree/eec23e014aabefacb22c02dbf1532aa3857ddd75).
- Static review of the README, Compose file, Dockerfile, entrypoint, Nginx configuration, and environment files in the [course Docker material](https://github.com/Developer-Akademie-Backendkurs/material.videoflix-docker-files).

The plans incorporate the interview decisions. P01 passed local verification and was pushed to GitHub. Proposed responses for undocumented API errors and unresolved technical details are marked as proposals or checks. The [work package plan](11_ARBEITSPAKETE.plan.md) and [test log](../docs/development/test_results.md) record the work and verification.

- P02a added account activation and passed verification in the Windows Docker setup. The activation design was reviewed visually before P02b. P02b added HTML and plain-text mail and RQ delivery. P02c connected registration to activation mail. Both passed verification in the Windows Docker setup.
- P03a added API login with JWT cookies. P03b added refresh and access-cookie authentication. P03c added logout and refresh-token blacklisting. All passed verification in the Windows Docker setup.
- P04a added password confirmation from a reset link. P04b connected reset requests to the mail job. Both passed verification in the Windows Docker setup. P04c documented the manual activation, login, and password reset checks in the course frontend and confirmed IONOS delivery.
- P05a added the category and video models. The migration and 101 tests passed in the Windows Docker setup. P05b added file storage and FFprobe validation. The migration, 113 tests, migration check, and Ruff passed. P05c added category management and MP4 upload in Admin. The local browser check, 121 tests, migration check, and Ruff passed.
- P06a generates HLS and a thumbnail in the private working directory. Local conversion, 130 tests, the migration check, and Ruff passed. P06b connected Admin upload to the RQ worker. The local test video reached `Ready`. The migration, 141 tests, migration check, and Ruff passed. P06c added Admin retries and cleanup on deletion. Both were confirmed locally. The 149 tests, migration check, and Ruff passed.
- P07a added the authenticated list of ready videos. The local browser check, 156 tests, migration check, and Ruff passed. P07b added caching and invalidation.

The [decision log](../docs/development/decisions.md) and [open findings](../docs/development/issues.md) track subsequent changes.
