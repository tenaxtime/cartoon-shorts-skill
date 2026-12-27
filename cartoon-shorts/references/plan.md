# plan.json

The whole Short is one file. Copy the shape from `example/plan.json`.
```
{ "size": [1080,1920], "fps": 30,
  "cast":   { "joe": {...} },
  "scenes": [ {...}, {...} ] }
```
Also possible at the top: `"look": "real"` (stone, wood and leaves from photos, the normal one) or `"drawn"` (flat colours with outlines), `"captions": false`, `"music_db": -15` (lower is quieter), `"music_from": 12` (start the song at 12 s), `"tail": 0.5`.

## Time
A scene begins on its first words: `"words": "then ran out"`. Copy three or four words from the script, in order. It lasts until the next one begins.
Inside a scene, a time is seconds from its start, or a word: `"@window"`, `"@window+0.2"`, `"@window-0.1"`. `"@he#2"` is the second "he". **Use words for everything that matters.** When the voice changes, everything moves with it.

## People
`"joe": {"shirt": "#22b8a0", "hair": "#7a4522", "stubble": true, "print": "arrows"}`
- `shirt` `hair` `skin` colours. `stubble`: true or a colour, short strokes along the jaw, good on a worn-out hero. `beard`: true (the colour of the hair) or a colour, a small one on the chin. `mustache` is a colour. One of the three for a person, and most people none. `part` (-0.4 to 0.4) moves the hair parting.
- `hat`: `top` `cap` `wide` `crown` `beanie` `chef` `engineer` (striped cap), with `hat_color` and `band`. `scarf`: a colour, a dotted neckerchief. `"print": "overalls"` puts work overalls over the shirt (straps, buckles, bib, pocket), `trim` is their colour.
- `print`: `arrows` `buttons` `suit` `sash` (the last two use `trim`), `police` (collar, tie, badge, belt; with a `cap` it gets a star), `robe` (long, for kings and judges), `jacket` (open, over a striped jumper), `number` (a prisoner's).
- `undies`: dot colour, for shorts instead of a shirt. Set `shirt` to a skin colour.
- People are white with thin black arms and legs. Colour goes into clothes, hair and hats, so leave `skin` alone.
- `glasses`: `shades` or `round`. `style`: `tuft` `knot` `curls` (hair).
- `width` `height` `head`: 0.85 to 1.35. Make everybody a different size, and give everybody a different main colour.

## A scene
```
{ "id": "chain", "words": "You see,", "place": "yard", "time": "late",
  "cast": [ { "who": "joe", "at": [-1.0, 1.6],
              "face": [[0,"sly"], ["@chained","shocked"], ["@window","sad"]],
              "pose": [[0,"hips"], ["@chained","scared"]],
              "walk": ["@escaped", "@times", -1.5, 0.35] } ],
  "camera": [[0,"full","joe"], ["@window","waist","joe"]],
  "fx": [["@chained","dust",[0.35,1.5,0.03]]],
  "sounds": [["@chained","clank",0.6]],
  "blend": 4 }
```
- `at`: metres. First number left and right, second one away from us. People are about 1.75 m. Keep two people 1.1 m apart or more.
- `face`: calm smug grin happy laugh worried scared angry shout sad surprised shocked evil sly think sip (`surprised` for a normal surprise, `shocked` only for the one or two big ones). Simple and a little bored is the normal look: calm, sly, think, smug. The big ones (`scared` `shout` `evil`) hit harder when they are rare. `evil` at most once in a Short
- `look`: `[x, y]` from -1 to 1, where he looks (x right, y down). Leave it out and he looks at whoever is next to him.
- `pose`: stand point point_left hips shrug cheer hold think scared hands_up bow, and quieter ones: rise sip cup shrug_r slouch across lean_in droop. Leaning ones: perch lounge wave_off brag hug peek flinch
- `sit`: true, he sits on the edge of whatever is under him: a bed, a crate, a bench. `facing` 1 or -1 is the way his knees point.
- `recline`: degrees, 48 for a deck chair, together with `sit`: he lies back with his legs out. Use pose `lie`. `straw`: `[0.07, -0.1]` runs a straw from a `coconut` he holds to his mouth.
- `talk`: `[[from, to]]` moves the mouth. Only for lines he says himself.
- `walk`: `[from, to, x start, x end]`, or `[from, to, x0, x1, y0, y1]` to come towards us or go away. Several in a row: a list of them.
- `slide`: same shape as `walk`, but he is dragged: a chain yanks him back, a door hits him. Quick, a third of a second.
- `hop`: `[0.4, "@own"]`, a small jump at each time: a fright, a cheer.
- `do`: `[[from, to, "flail"]]`, something he keeps doing: `flail` (arms everywhere) `wave` `fist` (shakes it at somebody) `fire` (a gun or anything that rattles him) `stomp` (a tantrum) `cower`. With the whole body, folded at the hips: `push` `pull` `saw` `inspect` (bends down to look at something) `puffed` (hands on his knees, out of breath). `facing` says which way. `push` together with a `walk` is somebody shoving a heavy thing along. His hands are 0.85 m in front of him and about a metre up, so the thing is that tall and its near side starts there; move it with a `slide` over the same time. Let two of them overlap by 0.4 s and he goes straight from one into the other.
- `leap`: `[[from, to, 0.9]]`, a jump that high. Together with a `walk` over the same time he flies in an arc. He dips before it, pulls his feet up in the air and gives when he lands, by himself. `spin`: `[[from, to, 1]]`, head over heels, -1 the other way. Leap + spin + walk = knocked flying.
- `z`: `[[0, 0], ["@one", 1.0]]`, how high he stands from that time: on a crate, on a truck.
- `ride`: `[from, to, x start, x end]`, carried along at an even speed without walking: on a truck, a horse, a boat. `bounce`: `[[from, to, 0.2]]`, bumping along.
- Above about 2.5 metres a second a `walk` turns into a real run by itself.
- `shake`: `[[from, to]]`, he trembles.
- `fall`: `[time, 1 or -1, seconds]`, he topples over to the right or the left and stays down. Leave a body's length free on that side.
- `turns`: `[time, "#a6e06a", seconds]`, his face slowly takes that colour from the chin up: sick, angry red, frozen blue.
- `show`: `[from, to]`, he is only there between those times.
- `hold`: `[[0,"mug"], [2,null]]`: pick hammer broom sword plank rifle mug beer cup lantern paper bag key coconut. It is in the right-side hand; `"facing": -1` puts it in the other.
- `swing`: `[[from, to]]` keeps hitting with what he holds, one hit every 0.9 s, the first one 0.25 s after the start. The blow lands about 0.8 m to his side, half a metre up. Put the target there and the sparks on it.
- `chain`: `[x, y, z]`, a point in the place his neck is chained to. A fourth number is when it appears: `[-1.5, 2.75, 1.75, "@chained"]`.
- `extra`: true for people in the background.
- `time`: day, late, sunset, night.
- `mood`: the light of this one scene, for indoor places above all: `{"shade": "#5468c0", "dark": 0.8, "sun": "#ffe2a6", "power": 9, "from": [0.75, 0.12, 0.58]}`. `shade` colours the dark parts, `dark` goes from 0.2 (deep shadow) to 1 (soft and even), `sun` and `power` are the strong light and `from` is where it comes from (right, away, up). Power 0 leaves only your lamps. A different mood for every place does more than any prop.
- `sign`: the words on the place's sign, one to three. `/` starts a new line.
- `blend`: pictures that melt into this scene from the one before. 3 to 5 for most cuts, 0 or left out for a hard one.
- `enter`: `"right"` `"left"` `"in"` `"out"` `"sky"`: one camera move that starts in the scene before and ends in this one. It brings its own short blend. Which one when: shots.md, Camera.
- `captions`: `"low"` when a close face would sit behind the words.

## Camera
`[time, size, target, {how}]`. It arrives at that time, then keeps creeping in a little.
- **`"flow": true` on the scene** joins its framings into one flight. `"hold": 1.4` on a framing lands there and stays that many seconds, creeping closer; the big move to the next one happens after it. One or two big moves in a scene, a hold after each. `take` is not needed then, `cut` still cuts.
- size: `far` `full` `waist` `chest` `face` `both` `prop`, or a number: how many metres tall the picture is. The width is a bit over half of that.
- target: a name, `"joe+cop"` (makes room for everybody), or a point `[x, y, z]`. A camera on a name follows that person. A prop works too, by its `what` or its own `"id"`: `"crate"`, `"crate+joe"`. The camera then rides along when it slides or drops.
- how, all optional: `side` degrees round to the right (minus = left), `high` degrees above him (minus = low, looking up), `lens` 38 normal, 55 to 62 wide and deep, `take` seconds the move lasts (0.85, slow moves want 1.5 to 2.6), `"cut": true` jumps there instead of moving, `roll` tilts the picture in degrees (for the one or two moments where things go wrong, never as a habit), `drift` 0 stands dead still.
- People always turn to face the camera, so 40 degrees round either way is safe. Walls and tables do not turn, so that is where the depth comes from. Check that nothing stands between the camera and him.

## Effects
`[time, kind, [x, y, z]]`: `dust` (feet stopping, something landing), `puff` (breath, smoke), `sparks` (metal on stone), `chips` (bits of stone or wood), `coins`, `drops`. `blast` (a wall breaking, pieces thrown at us), and `["@slam","shake",0.05]`, which shakes the camera when something heavy lands. A colour can come last. An effect always comes **from** something somebody does, on the same moment. A scene where nothing hits, lands or runs has none.

## Places
Ready to use: `street` `yard` `cell` `office` `cellar` `field`. Most stories need places of their own: read `places.md`, write them in `places.py` next to the plan.
Props: `desk` `table` `chair` `bed` `shelf` `bookcase` `barrel` `cask` `crate` `rock` `plank` `tree` `pine` `lamp` `house` `coins`, as `"props": [{"what": "barrel", "at": [1.2, 0.8]}]`. Props act too: `"drop": ["@built", 1.6]` lands at that word from 1.6 m up, `"slide": [from, to, x0, x1]`, `"tip": [time, degrees, seconds]` knocks it over, `"show": [from, to]`, `"z": 0.4` stands it higher. Your own: a function that starts with `(x, y)`, then `PROPS['cake'] = cake`.
`"inside": true` on a scene in an indoor place of your own.
