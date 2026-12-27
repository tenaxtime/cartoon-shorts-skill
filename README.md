# Cartoon Shorts

A free skill for Claude Code. Type one sentence, get a cartoon Short: Claude finds a strange true story, writes the script, builds every scene in Blender and joins the video.

## Download
**[cartoon-shorts.zip](https://github.com/tenaxtime/cartoon-shorts-skill/releases/latest/download/cartoon-shorts.zip)** (2.2 MB). The zip holds the whole skill. Click that link, not the green Code button.

The same files are also in the [`cartoon-shorts`](cartoon-shorts) folder on this page, if you'd like to look before you download.

## Want it faster?
This skill renders in Blender and a Short takes hours. My Cartoon Engine makes the same kind of Short in about 8 minutes, with no Blender. It's in my Skool: https://www.skool.com/tenax-ai-shorts-7802

## What you need
- A Mac with an Apple chip, or a Windows 10 or 11 PC. **Tested on a Mac. On Windows only the install and setup are tested so far.** On a PC a graphics card from NVIDIA or AMD is best. 16 GB of memory or more: a full-size video render uses 5 to 8 GB.
- Claude Code (the desktop app or the terminal).
- A voice: yours, or a voice tool you are allowed to use.
- An internet connection for the setup.

Claude installs the rest for you, all free: Blender and Python if you do not have them, and small parts like ffmpeg, which stay in the skill's own folder. It asks first, and you may have to type your computer password or click Yes.

## Setup
**The easy way.** Leave `cartoon-shorts.zip` in your Downloads folder, open Claude Code and type:

`Install the skill in my Downloads folder called cartoon-shorts.zip, then set it up.`

It says Ready when it is done. If `/cartoon-shorts` does not show up, type `/reload-skills`.

**By hand:**
1. Unzip the download. You get a folder called `cartoon-shorts`.
2. Put that folder in the `skills` folder inside `.claude` in your home folder. If there is no `skills` folder, make it.
   - Mac: in Finder press Cmd+Shift+G and type `~/.claude/skills`.
   - Windows: press Win+R and type `%USERPROFILE%\.claude`. If you get a `cartoon-shorts` folder with another `cartoon-shorts` inside, move the inner one, the one that has `SKILL.md` in it.
3. Open Claude Code and type: `/cartoon-shorts set yourself up`

When it says Ready, type: `/cartoon-shorts make a Short about the war Australia lost to birds`

## Good to know
- You choose three times: the story, the script and the draft. The rest happens by itself.
- Video renders use Blender's full-quality renderer and take several hours. Let them run overnight and keep the computer plugged in. If one stops, it continues where it was.
- Each Short gets its own folder. Yours, not inside the skill folder, so an update never touches it.
- To update, put the new zip in Downloads and type `Update my cartoon-shorts skill with the cartoon-shorts.zip in my Downloads folder, then set it up.`

## Licence
The skill is free software under the GNU General Public License, version 3 or later, see `LICENSE`. You may use it, change it and share it. If you share it, changed or not, it stays under the same licence. **The videos you make are yours**, publish them and earn from them, no credit needed.

Made by others: the caption font Libre Franklin (SIL Open Font License, `fonts/OFL.txt` in the zip) and the photos in `materials` (Poly Haven, CC0). Not affiliated with Blender or Anthropic.

## Something broke?
[Open an issue here](https://github.com/tenaxtime/cartoon-shorts-skill/issues/new) and say which computer you have and which step stopped.
