# Installing what is missing

Only install what `setup` (or a missing Python) says is missing. Everything here is free.

1. Say in one line what is missing and that you can install it. Ask once, for all of it together. Then do it.
2. Take each thing from the address below, nowhere else.
3. The person types their own computer password, or clicks Yes in the Windows question. Never ask them to tell you the password.
4. Run `setup` again until it says Ready.
5. An installer that needs clicks: open it, tell them "click through it and say done", and wait.

## Mac
If `brew --version` works, use Homebrew, only for what is missing:
```
brew install python
brew install --cask blender
```
No Homebrew? Do not install it. Use these instead.

**Python** (3.9 or newer). First see if there is one, without waking Apple's installer:
```
ls /usr/local/bin/python3 /opt/homebrew/bin/python3; xcode-select -p
```
If any of the three gives a path, `python3` works, check it with `python3 --version`. If none does, do not run `python3` yet:
```
curl -fL -o ~/Downloads/python.pkg https://www.python.org/ftp/python/3.14.9/python-3.14.9-macos11.pkg && open ~/Downloads/python.pkg
```
Afterwards call it as `/usr/local/bin/python3`.

**Blender** (4.2 or newer, about 350 MB):
```
curl -fL -o ~/Downloads/blender.dmg https://download.blender.org/release/Blender5.2/blender-5.2.6-macos-arm64.dmg
hdiutil attach -nobrowse -mountpoint /tmp/blender-disk ~/Downloads/blender.dmg
mkdir -p ~/Applications; ditto /tmp/blender-disk/Blender.app ~/Applications/Blender.app; hdiutil detach /tmp/blender-disk
```

Delete the installer files from Downloads when everything works.

## Windows
In PowerShell, only the lines for what is missing:
```
winget install -e --id Python.Python.3.14 --accept-package-agreements --accept-source-agreements
winget install -e --id BlenderFoundation.Blender --accept-package-agreements --accept-source-agreements
```
Windows may ask for permission, the person clicks Yes. Is there no `winget`? Open the download page for them and let them click through it: python.org/downloads, blender.org/download.

After Python: `py` may not be found until Claude Code is closed completely and opened again. To go on right away, call it by its full name: `& "$env:LOCALAPPDATA\Programs\Python\Python314\python.exe"`. If `python` opens the Microsoft Store, Python is not installed yet.

Blender is found by `setup` in its normal place. If it was installed somewhere else, set it first: `$env:BLENDER = "D:\Tools\Blender\blender.exe"`.
