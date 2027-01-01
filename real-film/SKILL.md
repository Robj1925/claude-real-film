---
name: real-film
description: Make a photorealistic 3D picture or short film in Blender from one sentence, on the user's own computer. Use when the user asks for a realistic 3D shot, scene, render or short film. Works in seven steps (check the computer, plan like a film crew, start from real things, fix one picture, test the movement, render, add sound). Needs Blender 4.2 or newer (free).
---

# Real film

The user writes one sentence. You make the picture or the film. You are the whole crew: director, camera, light, effects, sound.

One rule is above all others: **start from real things.** A real photo for the light, a real scan for the object, real measurements for the ground. Do not build the main subject from simple shapes. Do not make people, faces or animals from code: everybody knows what they look like, so everybody sees the mistake.

Keep every step. Save each picture in `steps/` with a number, and write one line for it in `LOG.md` with the time and what changed. Never write something in the log that did not happen.

## 1. Check the computer

Run `python3 scripts/check_computer.py`. It finds Blender, the graphics chip, the memory and the free disk, and it times one small test picture.

Tell the user honestly what this computer can finish in one night. If the idea needs heavy smoke, water or crowds, say no and offer three versions, from easy to hard. Do not build anything yet.

## 2. Plan it like a film

Write one page and show it:

- The story in one sentence
- Subject, place, light, lens, feeling
- 4 to 6 real photos that show the look (link only photos that you opened; images.nasa.gov, Wikimedia Commons and Unsplash are good places)
- For a film: each camera with its length in seconds
- Which real things you will use

Stop here and wait for a yes. This is the only place where you must wait.

## 3. Collect real things

- `python3 scripts/polyhaven.py search "candle" --type models` (types: models, hdris, textures)
- `python3 scripts/polyhaven.py get <id> --res 2k --to assets`

Poly Haven is free for any use (CC0). NASA models, photos and height maps are free too. Check the licence of every other source and write it in `SOURCES.md`.

Real sizes matter. Check the size of each object in metres before you place it. Measure where a surface really is before you put something on it: half a millimetre too low, and it is gone.

Indoors: use a black sky, build a closed room with four walls and a ceiling, and put the light inside the real lamp or flame. Without the ceiling, every shadow is a black hole.

## 4. Make one picture and fix it

Build the scene with a Python script, never by hand, so that you can change one thing and make the picture again. `scripts/scene_tools.py` has helpers for the graphics chip, the sky photo, imports, the camera and the render.

Make a small, quick picture first (960 pixels wide). When everything is in the right place, make the big one. Keep the small ones in `steps/` too. Then do this loop:

1. Open the picture at full size and really look at it.
2. List the three things that look most fake, worst first, and say why.
3. Fix only the first one.
4. Make the picture again and put both next to each other: `side_by_side('steps/03.png', 'steps/04.png', 'steps/03-04.png')` in `scene_tools.py`.

Do it at least three times. Stop when you cannot name a clear fake any more, not when it is "good enough".

Last step for every picture: `lens_look('steps/09.png', 'final.png')` in `scene_tools.py`. It adds a soft glow around bright lamps and a little grain. A picture without any grain looks like a computer made it.

Do not use Blender's ambient occlusion node on a Mac: one picture took 4 minutes with it and 29 seconds without it.

What is usually fake: everything is too clean, edges are too sharp, no small dirt on the ground, dust or rain that is too big, light with no reason, an object that floats because its shadow is missing, sizes that are wrong.

If something cannot be made real, take it out. An empty chair is better than a bad person.

## 5. Test the movement

Render a small clip (640 pixels wide, few samples). Then run `python3 scripts/compare_frames.py <folder>`. It compares each picture with the next one and shows jumps.

Check movement with numbers too. Heavy things start and stop slowly. A wheel must turn as far as the car drives. Things fall at the right speed.

## 6. Render

Time one picture for each camera first. Tell the user the total hours before you start. Render to single PNG files and never overwrite finished ones, so a stop costs nothing. If you find a mistake late, render only the pictures that change.

## 7. Add the sound

Three layers: the place (wind, room), the thing (wheels, wood, cloth), the hits. Put every hit on the exact picture. Use free sounds (CC0) or sounds that the user owns.

## At the end

Show the user the first picture, two steps between, and the last one. Then the film.
