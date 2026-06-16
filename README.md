# FYP FaceRecognition System for low resource devices (Desktop app)

This repository contains a desktop face recognition attendance system optimized for low-resource environments.

Features
- Live attendance using InsightFace (ArcFace embeddings)
- Blink-based liveness using MediaPipe Face Mesh
- DroidCam support (phone camera) and regular webcam
- Simple Tkinter GUI for registration and attendance viewing

Quick setup

1. Create and activate a Python virtual environment (Windows example):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the app:

```powershell
python project\app.py
```

Notes
- If you plan to use DroidCam, start the DroidCam app on your phone and either run the desktop client or use the IP/port shown on the phone.
- To push this project to GitHub, authenticate with the GitHub CLI (`gh auth login`) or set `GITHUB_TOKEN` and use the API commands in the CONTRIBUTING section below.

CONTRIBUTING / Pushing to GitHub

- Using gh CLI (recommended):

```powershell
gh repo create Ubaidullah28/FYP-FaceRecognition-System-for-low-resource-devices-Desktop-app --public --source=. --remote=origin --push
```

- Using GitHub API (requires `GITHUB_TOKEN` environment variable):

```powershell
curl -H "Authorization: token $env:GITHUB_TOKEN" -d '{"name":"FYP-FaceRecognition-System-for-low-resource-devices-Desktop-app","private":false}' https://api.github.com/user/repos
git remote add origin https://github.com/Ubaidullah28/FYP-FaceRecognition-System-for-low-resource-devices-Desktop-app.git
git push -u origin main
```

License

Add a license as needed.
