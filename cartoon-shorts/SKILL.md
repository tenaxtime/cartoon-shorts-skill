---
name: cartoon-shorts
description: Makes a finished vertical cartoon Short (50 to 80 seconds) out of one strange true story, with flat drawn people acting in a small 3D world, big changing faces, captions on every word, voice, sounds and music. Finds the story, writes the script, builds every scene in Blender with code and joins the video. Free, runs on Mac and Windows, needs no artwork. Use it when somebody wants a cartoon Short, a Short in the Ricks Clips style, a funny history or true story animation, or says "/cartoon-shorts", "make me a Short about", "animate this story".
---

# Cartoon Shorts

You do the work: story, script, scenes, checks, video. The person makes three choices and records or generates one voice. Talk to them in plain words, never about code.

**What makes these work, in order:** a strange story, faces that keep changing, somebody always doing the thing the voice says. How nice the grass looks comes last.

## Before the first Short
Run `python3 scripts/make.py setup` (on Windows `python` or `py`). It gets its own small parts by itself (numpy, pillow and ffmpeg, kept inside this folder). It needs Python and Blender, both free. If something is missing, or there is no Python to run it with, read `references/install.md`: say what is missing in one line, ask once, then install it the way it says there. When it is Ready, say so and give them one line to type next, like `/cartoon-shorts make a Short about the war Australia lost to birds`. Work in a new folder for each Short, outside this skill. No subagents, no other setup.

**On Windows:** write `py` wherever this says `python3`; if `py` is missing, `python`. If `python` opens the Microsoft Store, Python is not installed: get it from python.org. After installing it, close Claude Code completely and open it again, or it will not be found. Put folder names with spaces in quotes. If Blender sits somewhere unusual, set it first: `$env:BLENDER = "D:\Tools\Blender\blender.exe"`. The very first picture can take a few minutes while Blender prepares the graphics card; the stills after it are quick. A video that is open in a player is not overwritten, the new one gets a new name.

## The three stops
Only stop at these. Between them, keep going.

**1. Story.** Read `references/story.md`. Offer three true stories, or check the one they brought. They pick.

**2. Script.** Write `script.txt`, one paragraph per place, and run `scripts/check.py script.txt` until it says 0 FAIL. Show it. When they are happy, they make the voice and save it in the folder as `voice.mp3`: their own, or any voice tool they have the right to use. Tell them to keep it lively and close to the microphone. No voice yet? Carry on, the timing is guessed and moves to the real voice later.

**3. Draft.** Read `references/shots.md`, `references/plan.md` and `references/places.md`, look at `references/places.jpg`, write `plan.json` and, for new places, `places.py`, then:
```
python3 scripts/make.py time  FOLDER     when each line is said
python3 scripts/check.py      FOLDER     mistakes in the plan. Add --fit and it moves the cameras until nobody is cut off
python3 scripts/make.py look  FOLDER     small stills of every scene, on one sheet
python3 scripts/make.py moves FOLDER     tiny and rough, six pictures of every second on a sheet: judge the movement here
python3 scripts/make.py draft FOLDER     the whole thing, small
```
Video renders use Blender's full-quality renderer and take several hours. `draft` is small, so it finishes sooner than `final`. `look` and `moves` make stills and take minutes. So get the stills and the movement sheets right before you start a video.

**Movement first.** Run `moves` before anything else is polished and open every `moves_SCENE.jpg`: six pictures a second, in order. If two rows look alike, the scene is dead: give people a bigger action and the camera one big move and a hold (`references/shots.md`). `check.py` measures it too and fails a scene where the camera hardly travels. `moves FOLDER sceneid` does one scene again.

Look at `look.jpg` yourself and fix what is wrong **before** anybody else sees it. Go through "Look at the sheet" below. Do that at least twice. Then run `draft` and look at `strip1.jpg`, `strip2.jpg` and so on, which it makes: four pictures of every second, in order. Read it like a flip book: does something happen on every line, does the camera go somewhere and then rest, does anybody stand still for a whole row? Fix those scenes too. Then show them `draft.mp4` and ask what to change. One note changes one scene: only scenes that changed are rendered again.

**Then the real one:** `python3 scripts/make.py final FOLDER` gives `short.mp4`, 1080x1920. `draft` and `final` print how long is left after the first pictures and after every scene. Tell them that number, never a guess. If one stops halfway, run the same line again and it continues.

Long renders can outlast one command. Run `draft` and `final` in the background and check on them. The computer has to stay on and plugged in.

## Look at the sheet
Open `look.jpg` and ask, for every scene:
- Can I tell what the line says with the sound off? What *happens* in it? Standing and pulling a face does not count.
- Is the camera straight on again? Give it a side and a height.
- Is the face right for this word, and is it different from the last still?
- Is anybody cut off, standing inside something, or hidden? `look` prints a NOTE when a head is sliced.
- Open one still at full size. Is anything ragged, floating or doubled? Small sheets hide it.
- Is a hand really on the thing it holds, and does a swing end where the hit is?
- Is there something in front, something behind, and one patch of strong light?
- Would I stop on the first picture?
- Does any part look lazy next to the rest: an empty wall, a bare floor, a lonely box? Fix that part first.
- Would this place fit in `references/places.jpg` without standing out as the cheap one?

`make.py look FOLDER sceneid` shows one scene with more stills. Use it for anything with a hit, a catch or a run.

## Music and sounds
Optional, and both need files the person is allowed to use. Never download songs. `music.mp3` in the folder is mixed in quietly and dips under the voice. Sounds go in `sounds/` and are placed in the plan. Six to twelve in a whole Short is plenty: hits, doors, one drop. Studio sounds, not field recordings. The loudest moment of the file lands on the time you give. Free ones: mixkit.co, the person downloads them.

## Always
- True stories with a source. Jokes you made up are listed for the person.
- Your own characters. Never copy another channel's people, scenes or jokes.
- Real people who are alive: nothing humiliating or invented about them.
- Say what you could not check.

`example/` is a working project: the first half minute of a true story about a man who dressed up a pickaxe. Copy it somewhere and run `look` and `moves` on it to see everything work, and `draft` for the video. Its plan names sounds that are not included, so `draft` says they are left silent. That is fine; add files with those names to `sounds/` to hear them.
