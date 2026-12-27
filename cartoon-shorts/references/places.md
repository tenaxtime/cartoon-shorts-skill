# Building a place

Look at `references/places.jpg` first: that is the level every place has to reach. Nine are ready. `street` `yard` `cell` `office` `cellar` `field` work by name in the plan. `bakery` `ship` `station` are in `references/more-places.py`; copy the function you want into your `places.py`.

**A new place is put together from the finished parts below.** They are made of photographed stone, wood, rock and tiles and carry their own wear, so they look right next to each other. Never build a visible thing out of plain `box`, `tube` or `ball` when a part can do it: that is what looks cheap.

x is left and right, y goes away from the camera, z is up, in metres. People stand at y 0 to 1.5 and are 1.7 tall. Only about 2.5 metres of width shows in a normal shot, so put the good things between x = -1.6 and 1.6. The back wall goes at y = 2.5 to 3.3. Leave the front open.

```python
def bakery(night):
    room('plaster', '#e0b98a', '#7d5236', w=6, deep=3, high=3.2, panel='#7a4a34', gaps=[(-2.4, -1.2, 1.3, 2.5)])
    daylight(-1.8, 3.06, 1.3, 1.2, 1.2)
    oven(1.6, 2.5); table(-.2, 1.9, 1.7, .7); [loaf(-.8 + i * .32, 1.8, .79, .1) for i in range(5)]
    shelf(-.35, 2.86, 1.75, 1.5); barrel(-2.4, 2.4, .7, .28); lantern(.2, 1.5, 2.35, hang=.8)
PLACES['bakery'] = bakery
```
Give indoor scenes `"inside": true` in the plan, so the light is warm and soft. The six ready places know this themselves.

## Ground
`paving(col, size, y1=2.7)` slabs with moss · `cobbles(col, y1=2.6)` · `boards(x0, x1, y0, y1, col)` · `snow_ground(y0=2)` · `water(y0=1.5, z=-.9)` · `countryside()` grass, hills and a hedge far away · `meadow(x0, x1, y0, y1, count, height)` · `weeds(x0, x1, y0, y1, count)` along a wall

## Walls and openings
- `room(kind, wall colour, floor colour, w, deep, high, panel, beams, gaps, stone_floor)`: kind is `'plaster'`, `'planks'` or `'stone'`. `panel` is wood along the bottom of plaster, `None` for none. `beams` is a colour.
- `long_room(w, y0, y1, high, wall, floor, ceiling, door=(left, right, top), side_gap=(side, from y, to y, bottom, top), low=colour)`: a deep room of blocks with side walls and a ceiling, the camera stands inside it. **The best start for a cell, an office, a hall or a vault.** Example: `long_room(5, -4, 5.4, 3.5, '#4f8a80', '#8a5a3c', '#3d4a4a', door=(-.95, .75, 2.5), low='#6a3f2c')`. Add one or two `lamp`s and one big thing at the end of it.
- `stone_wall(x0, x1, y, high, col, band=.55, gaps=[...])` · `plank_wall(x0, x1, y, high, col)` · `fence(x0, x1, y)`
- A gap is `(left, right, bottom, top)`. Put something in every gap: `daylight(x, y, z, w, h, power, bars_=5)` indoors, `bars(x, y, z)` outdoors.
- `door(x, y, w, h, col, open_=True)` · `arch(x, y, z, w, h)` · `oven(x, y)` · `tiles(x0, x1, y0, z0, y1, z1)` a roof side · `house(x, y, w, high, wall colour, roof colour, lit=night)`

## Things
`table` `desk` `chair` `bed` `shelf` `bookcase` `books` `picture` `lantern` `barrel` `cask` `crate` `plank_pile` `sign` `street_lamp` `pipe` `wire` `studs` (nail heads) `cloth` (sail, curtain, flag, awning) `rope` `loaf` `beam` `rock` `rubble` `rock_pile` `tree` `pine` `vaultdoor(x, y, z, r)`. All start with x, y. The ones on a wall or a table have z after that. Colours and sizes are at the top of each function in `scripts/real.py`: read the line before you use it.

## Something that is not there
- Round things (pots, wheels, columns, bells): `lathe('metal', x, y, z, [(radius, height), ...], colour)`.
- Anything made of planks, beams or blocks: `p = Parts('wood'); p.slab(x, y, z, width, depth, height, colour, turn=.2); p.done()`. Kinds: `wood` `stone` `rock` `paint` (smooth painted) `cloth` `metal` `leaf` (coloured, matt) `plain`. Many slabs in one `Parts` are quick.
- Bent things (branches, pipes, handles): `bough('metal', [(x, y, z, radius), ...], colour)`.
Break big shapes into pieces the way the real thing is built. A cupboard is planks, a frame and two handles, not one box.

## Light
Every place needs one strong light with a direction. Outside that is the sun: `"time"` is `day`, `late`, `sunset` or `night`. Inside it is a window (`daylight`) or a `lantern`, and one weak `lamp(x, y, z, 45, '#ffcf9a', .5)` towards the camera if faces are dark.

## Before you call it done
Run `make.py look FOLDER sceneid` and put your picture beside `places.jpg`. Then check: something close to the camera at one edge · something far away or outside a window · wear or plants where walls meet the ground · no large empty wall · no part floating or sunk in another · a different pair of main colours than the scene before.

## Inked props

Anything the people wear or that is a joke of its own (a dressed-up pickaxe, a snowman, a dummy) looks best inked like them, not modelled. `drawn(x, y, draw)` does that: `draw(g)` gets the drawing board from `scripts/heads.py`. `g.shape(points, colour, line width)` fills and inks, `g.line` pulls a line, `sm()` rounds a shape, `lit3()` and `down()` shade it, and `draw_body`, `draw_hat` and `draw_head` can be used too. 0,0 is on the floor, up is minus, 395 is one metre. `dressed_pickaxe` in `example/places.py` shows it. Keep the important part visible: a hat that hides the pickaxe makes it a scarecrow.

`"look": "drawn"` at the top of the plan gives the flat drawn sets instead, with outlines. They use the simple helpers in `scene.py`. Do not mix the two.
