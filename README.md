<h1 align="center">Videoflix Backend</h1>
<p align="center">A backend project from the Developer Akademie course.</p>

## Table of contents

- [Project status](#project-status)
- [Planned stack](#planned-stack)
- [Project documentation](#project-documentation)

## Project status

The local Git repository and GitHub remote are set up. P01a adds the approved
specifications, development notes and this README. Django setup follows in P01b,
with the Docker services and startup checks in P01c.

The project will provide account registration, email activation, cookie-based
JWT authentication and authenticated HLS video playback for the course frontend.
Setup instructions and verified features will be added as implementation progresses.

## Planned stack

Python 3.12, Django 5.2 LTS, Django REST Framework, PostgreSQL, Redis, Django RQ,
FFmpeg, Docker, Gunicorn and Nginx.

## Project documentation

- [Planning overview](plan/00_START.plan.md)
- [Work packages](plan/11_ARBEITSPAKETE.plan.md)
- [Development progress](docs/development/progress.md)
- [Decisions](docs/development/decisions.md)
- [Test results](docs/development/test_results.md)
- [Issues and resolutions](docs/development/issues.md)
- [Project log](process.md)
