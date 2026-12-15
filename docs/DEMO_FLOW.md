# Local demo and clean-start check

[README](../README.md) · [Implementation review](IMPLEMENTATION_REVIEW.md)

## First start from a clean checkout

Use a new directory and the revision intended for submission. Run the existing
Compose stack down from its own checkout before starting this one. The course
Compose file uses fixed container names and binds host port 8000. Plain
`docker compose down` removes the old containers and leaves their named volumes
available for the next start. To check a commit before publishing it, pass the
path of your local backend repository to `git clone` in place of the GitHub URL.

```cmd
git clone https://github.com/CZX93-BW/videoflix-backend.git videoflix-abnahme
cd videoflix-abnahme
copy .env.example .env
notepad .env
```

Set separate local values for `SECRET_KEY`, `DB_PASSWORD` and
`DJANGO_SUPERUSER_PASSWORD`. Keep the account email backend on console for
the demo. The project name below gives this run its own named volumes.

```cmd
docker compose -p videoflix-abnahme config --quiet
docker compose -p videoflix-abnahme up --build -d
docker compose -p videoflix-abnahme ps
docker compose -p videoflix-abnahme logs --tail=80 backend
```

Open the [Django Admin](http://127.0.0.1:8000/admin/) and sign in with the
username and password from the new `.env`. Run the
[quality checks](../README.md#quality-assurance) with `-p videoflix-abnahme`
after `docker compose`. A restart should preserve the account.

```cmd
docker compose -p videoflix-abnahme restart backend
docker compose -p videoflix-abnahme logs --tail=40 backend
```

## Playback and account checks

1. In Admin, create a category and upload a short MP4 at 1080p or higher.
   Wait for **Ready**. The worker creates the thumbnail and HLS variants.
2. Clone the course frontend into a separate directory. Start a static server
   there with `py -3 -m http.server 5500 --bind 127.0.0.1` on Windows or
   `python3 -m http.server 5500 --bind 127.0.0.1` on Linux or macOS.
   [Course frontend repository](https://github.com/Developer-Akademie-Backendkurs/project.Videoflix)
3. Use the registration page, then open the activation link from the console
   mail in the backend logs. Sign in with the email address. Keep the ports
   and host name shown in the [README](../README.md#frontend-and-demo).
4. Open the uploaded video. Switch between 480p, 720p and 1080p, pause, seek
   and enter fullscreen. Log out and confirm that the login screen returns.
5. Request a password reset and open the new console-mail link. Set a new
   password and sign in with it.

## Finish the clean-start check

```cmd
docker compose -p videoflix-abnahme down
```

The clean-start volumes remain under the dedicated project name. Start the
regular stack from its original checkout when you want to resume using it.
