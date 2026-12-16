# Basalto Editor

**English** · [Português (BR)](README.pt-BR.md)

**From raw footage to first cut, powered by your AI assistant.** Trim clips from a local video, reframe for vertical/horizontal/square, add animated titles and captions, normalize audio (`-14 LUFS`), and export an H.264 MP4 with automated technical QA — 100% on your machine. Pilot release for **Windows 10/11 x64**. Recommended with **Antigravity**, and also works with **Codex**, **Claude Code**, or the terminal directly.

[Download ZIP](https://github.com/KDORES/basalto-editor/archive/refs/heads/main.zip) · [Latest Release (`v0.1`)](https://github.com/KDORES/basalto-editor/releases/latest) · [Watch 9s MP4 Demo](demo.mp4) · [Original Source Video](paisagem.mp4) · [Agent Skill (`SKILL.md`)](skills/basalto-editor/SKILL.md)

<table>
  <tr>
    <td align="center"><img src="demo.gif" alt="Basalto Editor 9-second vertical demo" width="240" /><br /><sub>9-second animated demo (9:16 vertical)</sub></td>
    <td align="center"><img src="previa.jpg" alt="Automated 3x2 visual contact sheet from demo" width="360" /><br /><sub>Automated 3×2 QA contact sheet</sub></td>
  </tr>
</table>

## Why Basalto Editor?

- **Built for AI coding agents:** Comes with `skills/basalto-editor/SKILL.md`, `AGENTS.md`, `GEMINI.md`, and `CLAUDE.md` so Antigravity, Codex, and Claude Code follow a safe, structured editing workflow.
- **Non-destructive by default:** Every render creates a new timestamped folder inside `saidas/`. Your source footage stays untouched.
- **Automated technical QA:** Every export runs black-frame detection (`blackdetect`), two-pass loudness normalization (`-14 LUFS`, `-1 dBTP` ceiling), JSON triage (`OK` / `REVISAR`), and generates a 3×2 visual contact sheet (`JPG`).
- **Local & private:** Rendering (FFmpeg) and optional transcription (`faster-whisper`) run locally on your PC.

## Quick Start (Try the 9s Demo)

1. Install [Python for Windows](https://www.python.org/downloads/windows/) (**Python 3.11–3.13, 64-bit**) with `py` or `python` available.
2. Download the ZIP above and **extract everything** to a local folder (avoid shared or cloud-synced folders for private footage).
3. Double-click `Iniciar.cmd` and pick **1 Antigravity**, **2 Codex**, or **3 Claude Code**. The first run uses the internet to install `imageio-ffmpeg` into a local `.venv`. The demo does **not** require an AI account.
4. Open the newest folder inside `saidas/` and compare `demo.mp4` against `paisagem.mp4`. The demo trims 12 seconds into three 3-second scenes, adds animated titles, and normalizes audio. `demo.json` holds the technical measurements and the `.jpg` shows six sampled frames.
5. To edit with your AI assistant, open the **entire project folder** in your chosen tool (with terminal access enabled). In Antigravity, reopen the folder if it was already open during installation.

## Edit Your Own Video

Place a copy of your recording inside `entrada/`, open a chat in the project folder, and try a prompt like:

> Read `AGENTS.md` and use Basalto Editor. Analyze my video in `entrada`. I want a vertical Reels preview with natural cuts that keep the flow of speech. Keep the face centered and normalize the audio. Show me the preview path, the contact sheet, and anything I should review. Do not publish.

For subtitles, provide an existing UTF-8 `.srt` synced to the source video or ask for local transcription. Optional offline transcription installs `faster-whisper` and downloads the speech model on first use (can take time on CPU). Always review proper names, acronyms, numbers, and cut timings.

**Every iteration creates a fresh output folder.** To request changes, cite the timestamp and adjustment — for example: *"At 4 seconds, keep the full frame with `--encaixar`. Remove the title, keep captions, and render a new version."*

## CLI & Assistant Setup

Run in PowerShell from the repository root (if Windows only recognizes `py`, use `py -3` instead of the first `python`):

```powershell
python instalar.py --ia antigravity --demo
.\.venv\Scripts\python.exe basalto.py analisar "entrada\my-video.mp4"
.\.venv\Scripts\python.exe basalto.py editar "entrada\my-video.mp4" --cortes "0:5.2,6:12" --titulo "First step"
```

Replace `antigravity` with `codex` or `claude` as needed — all three use the same local engine. Installing for Antigravity copies `skills/basalto-editor/SKILL.md` into `.agents/skills/basalto-editor/SKILL.md`. Global assistant settings and system `PATH` are never modified.

| Goal | Flag / Command |
|---|---|
| Keep full composition (letterbox/pillarbox) instead of cropping | `--encaixar` |
| Keep a right-side subject framed in vertical crop | `--foco 0.75` (`0` left to `1` right; default `0.5`) |
| Change aspect ratio | `--formato horizontal` (16:9) or `--formato quadrado` (1:1). Default: `vertical` (9:16) |
| Pick source cut intervals (seconds) | `--cortes "2:9,12.3:17"` (dot decimals). Omit to include the entire video |
| Burn subtitles from a source-synced SRT | `--srt "entrada\captions.srt"` (UTF-8). Timestamps remap automatically to cuts |
| Auto-transcribe selected clips offline | Run `python instalar.py --ia antigravity --voz` once, then pass `--transcrever --idioma en --modelo small` (use `--modelo tiny` on modest CPUs; default `--idioma pt`) |
| Verify installation & run offline tests | `.\.venv\Scripts\python.exe basalto.py diagnostico` and `.\.venv\Scripts\python.exe teste.py` |

## Current Limits (`v0.1`)

- One source video per assembly, up to 25 cut intervals. Test a 6–12 second slice before processing long footage. Supports MP4, MOV, MKV, M4V, and WebM with readable duration. Exports H.264 30 fps, AAC audio (when present), at `1080×1920`, `1920×1080`, or `1080×1080`. Crop focus is fixed per render — check movement and faces.
- `analisar` flags silence pauses as editorial hints only. Black-frame triage flags segments ≥ `0.10 s` that are nearly pure black. Audio target is `−14 LUFS` (±1 LU tolerance) with `−1 dBTP` ceiling. **Exit code `2`** means manual review is required — always watch and listen to the full export before sharing.
- If setup stops, check internet access, free disk space, Python version, and folder write permissions, then re-run `instalar.py`. If cropping hides something important, re-run with `--encaixar`.
- Pilot tested locally on Windows 10/11 x64. Automatic instruction loading depends on each assistant and version. Final editorial approval is always yours.

## Privacy & Licenses

Video rendering and optional transcription run locally on your machine. Initial installation and first-time Whisper model downloads access the internet. Your AI assistant may send conversation context to its provider according to your plan and permissions. For sensitive footage, run commands locally outside shared folders and never upload private recordings, transcripts, or logs to GitHub. The strict `.gitignore` allowlist helps prevent accidental commits, though it does not block manual uploads.

Original code and demo media are licensed under [MIT](LICENSE). [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg), [FFmpeg](https://ffmpeg.org/legal.html), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), and speech models carry their own licenses. No FFmpeg binaries or model weights are stored in this repository.
