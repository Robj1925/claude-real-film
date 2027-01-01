# Real Film for Claude Code

A free Claude Code skill that makes photorealistic 3D pictures and short films in Blender from one sentence. Claude checks your computer, makes a plan, gets real 3D scans, and then repairs its own picture again and again until it looks real.

![A chess game at night, lit by one candle: the first picture is much too dark, the last one looks like a photo](docs/chess-first-last.jpg)

*Left: the first picture. Right: the last one, after 14 rounds and 28 minutes. The only input was one sentence.*

**Setup guide with both prompts from the video:** https://automatewithrobby.fyi/blog/claude-blender-real-film-skill-setup-guide.html

> 🤖 **Make your first AI video today, step by step:** [Join AI Academy on Skool](https://www.skool.com/ai-academy-with-robby-6849/about)

## What you need

- [Claude Code](https://claude.com/claude-code), in the terminal or in the Code tab of the Claude desktop app
- [Blender 4.2 or newer](https://www.blender.org/download/) (free)
- Python 3

There are no packages to install and no API keys. Blender uses the graphics chip of your own computer. I made and tested the skill on a Mac mini M4 with Blender 5.3.

## Install

**With the zip:** download [real-film.zip](https://github.com/Robj1925/claude-real-film/releases/latest/download/real-film.zip), unzip it, and put the folder `real-film` in `~/.claude/skills`.

**With the terminal:**

```bash
git clone https://github.com/Robj1925/claude-real-film.git
mkdir -p ~/.claude/skills
cp -R claude-real-film/real-film ~/.claude/skills/
```

**Or let Claude Code do it.** Paste this:

```text
Clone https://github.com/Robj1925/claude-real-film and copy its real-film folder into ~/.claude/skills. Then check that Blender 4.2 or newer and Python 3 are on this computer.
```

Start a new Claude Code session after the install.

## Use it

Type one sentence:

```text
real-film: an unfinished chess game at night, lit by one candle
```

Claude tests your computer and writes a short plan. Nothing happens until you say yes.

## The seven steps

| Step | What Claude does |
|---|---|
| 1. Check the computer | Times one test picture and tells you what your computer can finish in one night |
| 2. Plan it like a film | Story, light, lens, and real photos that show the look |
| 3. Collect real things | Free 3D scans from Poly Haven, free models and maps from NASA |
| 4. Fix one picture | Names the three things that look most fake, repairs the worst one, and looks again |
| 5. Test the movement | Compares each picture with the next one and shows jumps |
| 6. Render | Tells you the total hours before it starts. A stop costs nothing |
| 7. Add the sound | The place, the thing, and every hit on the exact picture |

The full rules are in [`real-film/SKILL.md`](real-film/SKILL.md).

## The film that started it

![Four pictures from a film about a rover alone on the Moon](docs/moon-film.jpg)

These steps come from a 40 second film about a rover alone on the Moon. It has 972 pictures and took about five hours to render on a Mac mini. The ground is NASA's height map of the Apollo 17 valley, and the rover is a free NASA 3D model. NASA does not sponsor or endorse this project.

## Good to know

- A picture takes minutes. A film takes hours.
- Do not ask for people, faces or animals. Everybody knows what they look like, so everybody sees the mistake.
- Heavy smoke, water and crowds need a stronger computer. The skill says no and gives you easier versions.

## License

MIT. The scans from Poly Haven are CC0. Your pictures and films are yours, also for commercial use.
