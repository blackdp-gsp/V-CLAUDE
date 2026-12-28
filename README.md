# V-CLAUDE GOD-OS

![V-CLAUDE](images/vclaude-banner.png)

**V-CLAUDE** is a personal AI assistant that runs on your own computer. It opens as a desktop
window (or in your browser), keeps your chats on your machine, and can search the web, read
documents, look at images, and transcribe voice notes.

> **Status: BETA 72.1.0.** Expect rough edges. Replies come from free AI models, so quality
> varies. See *Known limits* below.

Created by **Pragadeesh**.

---

## Features

- **One chat view.** Normal chat and agent mode share the same screen.
- **Desktop window.** F11 toggles full screen. Right-click, refresh and view-source are disabled in the app window.
- **Dark mode by default.** Switch to light mode in Settings.
- **Model choice.** Use `/fast`, `/smart`, `/code` or `/auto` to pick a style of model.
- **Agent mode.** Type `/agent <task>` for read-only work, or `/agent write <task>` to allow changes. Every change is listed.
  - Web search, image analysis, document reader (PDF, Word, PowerPoint, Excel, text, Markdown, CSV, JSON, HTML), voice-to-text and document creation.
- **Your own keys (optional).** Add Google AI Studio, Groq or OpenRouter keys in Settings. Keys stay on your computer.
- **Backups and a guardian.** The app restarts itself if the server stops, and keeps backups in `backups/`.
- **In-app updates.** V-CLAUDE tells you when a newer release is available and can install it (see *Updates*).

## Requirements

- Python **3.11 or newer** (Windows, macOS or Linux)
- About 2 GB of free disk space for the app and the speech model
- An internet connection for AI replies and web search

## Install and start

1. Unpack the release (see *Getting the release* below).
2. Install the optional agent tools:
   ```
   pip install -r REQUIREMENTS-AGENT.txt
   ```
3. Start V-CLAUDE in one of these ways:

| Goal | Windows | macOS / Linux |
|---|---|---|
| Desktop window (recommended) | double-click `START-V-CLAUDE-GOD-OS.bat` | `./START-V-CLAUDE-GOD-OS.sh` |
| Run the desktop app directly | `python "main(app).py"` | `python3 "main(app).py"` |
| Run the web server only | `python "main(web).py"` | `python3 "main(web).py"` |

The web server listens on `http://127.0.0.1:3500`. Sign in with the password you were given.

## Getting the release

The release is split into parts of about 23 MB, so it can be uploaded and downloaded easily.

1. Download every `V-CLAUDE-GodOS-BETA-*.zip.part*` file, plus `SHA256SUMS.txt` and `extract_vclaude.py`, into one folder.
2. Run `python3 extract_vclaude.py` (Windows: `py extract_vclaude.py`).
   The script checks each part against the checksums, joins them, and extracts them safely into `V-CLAUDE-GodOS/`.

Manual join, if you prefer: `copy /b V-CLAUDE-GodOS-BETA-*.zip.part* V-CLAUDE-GodOS.zip` (Windows) or `cat V-CLAUDE-GodOS-BETA-*.zip.part* > V-CLAUDE-GodOS.zip` (macOS / Linux), then unzip it.

## Updates

- V-CLAUDE checks for a newer release when it starts and every 6 hours.
- When one is found, a banner appears. **Update now** asks for confirmation, downloads the release, checks every file against the release checksums, backs up the current code to `backups/`, and installs the new files.
- Restart V-CLAUDE after an update.
- These are never replaced by an update: `data/` (your chats and settings), `workspace/`, `uploads/`, `knowledge_vault/`, `backups/`, your API keys, the `LICENSE` and this `README.md`.
- If an update fails, the files are restored from the backup.

## Your data

| Folder | What it holds |
|---|---|
| `data/` | chats, projects, settings, logs |
| `uploads/` | files you attach |
| `workspace/` | files the agent may read or create |
| `knowledge_vault/` | saved knowledge |
| `backups/` | automatic backups and update backups |

Back up the whole folder before you move to a new computer.

## Known limits

- Replies come from free AI models. Answers are often shorter and less accurate than paid assistants.
- Web search quality depends on the search source. Specific or local topics may return poor results.
- Voice-to-text (`faster-whisper`, `base` model) makes mistakes with names and technical words.
- Agent steps can be slow on free models.
- Video tools are not included.

## Troubleshooting

- **The window does not open:** run `python "main(web).py"` and open `http://127.0.0.1:3500` in a browser.
- **Voice-to-text fails:** run `pip install -r REQUIREMENTS-AGENT.txt` again. Use `av` version 15 or older (`av<16`).
- **An update says it cannot reach the server:** check the internet connection. GitHub may be rate-limiting; try again later.

## License

See [LICENSE](LICENSE). Third-party components and their licenses are listed in
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
