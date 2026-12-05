# Anime Love
College demonstration: Flask, HTML/CSS, SQLite locally, PostgreSQL online.

## Windows PowerShell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
$env:ADMIN_EMAIL='admin@example.com'
$env:ADMIN_PASSWORD='ChooseYourOwnStrongPassword123!'
.\.venv\Scripts\python app.py
Open http://127.0.0.1:5000. Register customers separately. Admin credentials are created on first startup; changing environment variables does not reset existing passwords.

## Online
Upload project files to a GitHub repository (exclude .venv and instance). Create a PostgreSQL database and Python web service on Render. Set build command `pip install -r requirements.txt` and start command `gunicorn app:app`. Set DATABASE_URL to the database connection URL, SECRET_KEY to a strong random secret, ADMIN_EMAIL and ADMIN_PASSWORD (12+ characters). Deploy and share the HTTPS service URL. Hosting and database costs/limits depend on provider plan. Keep secrets out of GitHub.

Admin adds one record per movie or episode using direct HTTPS MP4 URLs and poster URLs. Use only media you own or have permission to distribute. No copyrighted anime is bundled. External media host must support browser playback and bandwidth; download links may open instead of saving if host does not send attachment headers. This is a starter, not a production streaming service: no transcoding, CDN integration, DRM, password recovery, rate limiting or grouped season navigation. Use licensed object storage/CDN for scaling. No actual public deployment has been performed.
