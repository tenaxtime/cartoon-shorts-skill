# Faces, acting, camera

## Faces come first
A still face looks dead however good the set is. In every scene the face changes when the words change.
- One or two changes in a scene, each caused by something: he sees it, he hears it, he gets away with it.
- The change lands on the word that causes it.
- Then leave it. A face held for a second or two is acting, a new face every half second is twitching.
- Anybody watching reacts a beat later than the person doing it.

## Acting
**Everybody does the verb.** The voice says "waited": he sneaks up and hides behind the gun. "Ran": he runs. "Confident": he leaps onto the crates and poses. A person who stands in the middle and swaps poses is the most common reason a Short looks dead.
- Big before small: run, leap, swing, stomp, flail, ride, get knocked over, get chased. Pointing and shrugging are for the moments in between.
- Let things hit people. An emu runs through him, a door throws him back, he bounces off the truck (`leap` + `spin`).
- **Weight shows in the waist.** Somebody who works, looks at something low or is worn out folds at the hips (`push` `pull` `saw` `inspect` `puffed`). An upright person moving only his arms looks like cardboard. At least every third scene has a bent body in it.
- The thing moves because of him, from the same moment and at the same speed. Then it does something he did not want.
- People come in and leave: they march in, burst in, get dragged out. Do not just be there when the scene opens.
- One clear action at a time, and the still face right after a wild one is often the joke.
- Nobody walks through a wall, a table or another person.

## Something happens on every line
This decides if the Short is worth watching. Two people standing and swapping faces is a slideshow, however nice it looks. Before you write a scene, finish this sentence: **"On the word ___, ___ happens, and you can see it with the sound off."** A shirt drops onto the pickaxe. He bursts through the wall. The chain yanks him off his feet. The planks land and he jumps. He goes green and topples.
- The event lands on its word, not near it.
- Things arrive: they drop, slide, break or get thrown. They are not just there when the scene opens.
- Then somebody reacts. The reaction is often the funniest part, so give it its own framing.
- If nothing can happen on a line, the line is probably not needed.

## Camera
**One or two big moves in a scene, and calm after each.** A dive, a swoop, a fast pull back: half a second to a second, a long way. Then it lands on what the voice names and holds 0.5 to 3 seconds, only creeping closer, while the person acts. The calm is what makes the move feel big. Moving all the time at one speed is as dull as not moving.
Use `"flow": true` on the scene so the moves join into one flight, and `"hold": 1.4` on the framing where it lands. Ways to use the big move:
- **Dive**: high over a thousand birds, then down to one worried farmer.
- **Follow the thing**: a gun falls out of the sky and the camera comes down with it.
- **Soar**: he gets knocked flying, and up we go to see how bad it is.
- **Snap to the face**: on the line that shocks him, then hold on him thinking.
- **Ride along**: the target is his name while he marches or drives. The world rushes by, he stays put in the picture. That counts as calm.
**The move starts when the action starts.** He bends, the camera goes down with him. The thing rolls off, the camera swings round after it. A move with no reason in the picture looks like a mistake.
**The best big move changes where things are going.** We watch from the side, then swing in front, and now it comes straight at us.
The people the scene is about never leave the picture during a move. Check every quarter second of it.
Change the size a lot (12 to 3.7, 4 to 1.7). A move from 3.5 to 3.0 is not a move. Put the start of a move at the end of the last hold, so nothing drifts in between.
**Shake** only for a real impact, one or two in a scene. More is jarring.
- Go 10 to 35 degrees round, whichever way shows both the person and the thing. Straight on looks like a stage.
- Low (`high` -4 to -14) makes a person big and powerful. High (20 to 40) makes him small and trapped. Use both in a Short.
- `lens` 50 to 60 makes a room deep. Close on a face, stay near 46 or the head bends.
- Put a framing on the word that matters. Without `flow`, `take` is how long the move lasts, 1.5 to 2.6.
- **Everybody who matters is whole and in the picture.** Nobody is cut in half by the edge. Two people need a picture about 3.4 m tall, three need 4, a crowd 4.5. If it does not fit, move the people closer together before you move the camera back.
- Go close (under 2.5) only a few times in a Short, for the face that sells the joke.
- `cut` when it should feel sudden. `roll` a few degrees when things go wrong, once or twice in a Short.
- **From one scene into the next in one move.** Most changes of place are a camera move, not a cut. `"enter"` on the new scene: the old scene starts the move, the new one finishes it.
  - `"right"` / `"left"`: the camera swings that way and lands in the new place. Somebody arrives, "meanwhile", the other side.
  - `"in"`: it dives forward and comes out in the new place. Going to where the voice names, into a door, a map, a face. `"out"`: it backs away.
  - `"sky"`: it looks up, and comes down somewhere else. Something flies up, time passes, a new town.
  The camera turns about 30 degrees past the last framing: look at one still there, a wall that ends or an empty field shows.
  Pick the one the action already does: the thing flies up, so the camera goes up. Two the same in a row is a tic. A plain `"blend": 4` for a quiet change, a hard cut only for a shock.
- **Really big moves** change the size five times or more: from his face (3) to the whole village (25), or down from the clouds to his hands. One in every two or three scenes, on the line where the story gets bigger or smaller. Give it 0.8 to 1.2 seconds, then hold.
- **Ride along with the thing.** The target of a framing can be a prop: `"cheese"`, or `"cheese+joe"` to keep the chase in one picture. Start on both, let him fall behind, stay with the thing.

**Think about each shot, don't pick from a list.** Ask what the line is really about, what the viewer has to see, and what they should find out a moment late. Then place the camera for that. These are sparks, not a menu. If two scenes in a row look the same, change the place or the height, not just the side.

## Every line gets its own picture
Write the thing said next to each scene. If the words name a chain, we see the chain pull tight. Two or three short lines can share one scene when they happen in the same place: something new walks in, drops or breaks on each of them. About 16 to 22 scenes is right for 60 to 75 seconds.

## Effects
Only as the result of something: feet stop, dust. Metal meets stone, sparks and chips. Something heavy lands, dust along the floor. Small, quick, on the exact moment. Most scenes have one or none.

## Places
A place is not a wall with people in front. How to build one is in `places.md`. Every one gets these six:
1. **A floor with lines that run away from the camera**: planks, tiles, paving, tracks. This is what makes it deep.
2. **Something close, cut off by the edge of the frame**: a barrel, a table corner, a railing.
3. **A far layer you can see out to**, paler than everything in front: hills, a tower, a window with a view.
4. **One strong light with a shape**: sun through bars, a lamp pool, a long shadow.
5. **Two main colours**, and the next place gets a different pair.
6. **One sign of one to three words**, when a real place would have one.
Then one small thing that belongs only there and tells you who lives in it.

## So that nothing looks like a toy
Look at each thing twice as large before you call it done. The whole picture hides these.
1. **Nothing is one flat colour.** Every part has a lighter top edge, a slow change across it and a darker underside.
2. **Smoke is soft and see-through, a lamp spills light on what is near it.** Balls of smoke and a lamp that is only a yellow disc look like plastic.
3. **Shiny things are mostly dark**, with one or two small glints that are nearly white.
4. **Stripes, folds and planks follow the shape** they are on.
5. **There is something behind every gap**: wheels behind bars, a room behind a window, shade under a cart.
6. **Faraway things stay sharp.** A blurred background turns the world into a model on a table.
And the far layer always has something alive in it: a cloud, smoke, a bird, somebody who does not care.

## Squash
The renderer does it by itself on every new face, pose, stop and while someone talks. Do not add bounces on top. For a joke that needs a dead still face, change nothing for a second.
