# linkpipe

## Have you ever randomly come across an amazing song on youtube but just couldn't find it on spotify? If you have spotify premium, you can use this tool to easily download files to your computer and put them on your local spotify to have ready whenever you want!

LinkPipe is a Windows 11 software app to use yt-dlp and ffmpeg to download mp3/mp4 files from a link into a folder easily. I orginally built this for importing random songs on youtube or soundcloud onto spotify and this build will do that fine, however there is a possibility that mp4 files also work but they are untested. This project is currently a christmas present, at least this build of it will be and im not sure what else I would add.

If you have any questions, concerns, or suggestions please contact axuko on discord.

## Quick Start (No Setup Required)

1. Click **Releases** on the right side of this page.

2. Under **Assets**, download **`linkpipe.exe`**.

3. Double-click `linkpipe.exe` to open the app.

---

## How to Use LinkPipe

1. **Paste a URL** (video or playlist link) into the box at the top.

2. Choose **Audio Only (MP3)** from the **Format** menu for Spotify songs (or pick MP4 if you want video, *ONLY AUDIO TESTED ON THIS RELEASE*).

3. Click **Browse...** to choose where files are saved *(your folder and settings save automatically)*.

4. Click **Download**.

To toggle **Metadata** (Title, Artist, Album) or **Cover Art** embedding, click the **⚙** icon in the bottom-right corner. You can also click **Open Help File** inside Settings anytime for quick notes.

---

## Adding Your Songs to Spotify

1. Open **Spotify** on your computer and go to **Settings**.

2. Scroll down to **Your Library** and turn on **Show Local Files**.

3. Click **Add a source** and select the folder where LinkPipe saves your music.

4. Your downloaded tracks will appear inside the **Local Files** playlist in your Library.

---

## Running from Source (Optional)

If you ever want to run or edit the Python code directly:

```bash
pip install -r requirements.txt
python linkpipe.py

