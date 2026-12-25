# Reunion vlog

A vertical vlog (2 min 23 s) of a day out after five years apart. This folder holds the edit itself (as code) and the
research behind it.

**The footage, photos, transcripts and finished video are deliberately not here**, because this repository is public.
`.gitignore` blocks them from being added by accident.

## The rules this edit follows

- No emojis, no stock meme sounds, no voice effects, no sparkle or shake transitions.
- The jokes are the ones that happened. On-screen text states a fact or repeats what was said; it never explains a joke.
- Music stops when something funny happens, and starts again on the next beat.
- Let it breathe. Whole takes play out, pauses included, with slow camera glides instead of jump cuts. The first version was
  95 seconds and 57 shots; this one is 143 seconds and 32.
- Zoom only on a punchline.
- Stickers are drawn for this video, all in one ink-and-paper style. Each one belongs to the line being said, stays off
  faces and captions, and goes when the line is over.
- One caption colour per person, sampled from what each was wearing. Italic text is the narrator.
- Mistakes stay in: blinks, blur, the wrong candle.

The reasons for these, with links, are in [research.md](research.md).

## Running order

| Time | Section | Joke |
|---|---|---|
| 0:00 | Candle test | The answer is printed on the box the whole time |
| 0:10 | Breakfast, four photos | Attempts one to four at a nice photo |
| 0:21 | Supermarket | "we could have gone anywhere" |
| 0:28 | Bedsheet review | Zero is not possible, so it gets a one |
| 0:44 | Packaging photo | "I don't feel represented" |
| 0:50 | Water bottle | Koala, in one take |
| 1:02 | Bucket | The long wait before "ice bucket challenge" |
| 1:13 | The lid | A full minute, shown with the real clip time |
| 1:23 | Candle test, reversed | Same trap, other person |
| 1:44 | Pizza | "tell them what it's named" / "delicioso" |
| 2:07 | Goodbye | Slower, guitar, one last photo |

## Files

| File | What it does |
|---|---|
| `edit/cut.py` | The edit: every shot, in-point, length, zoom, caption and music cue. Change this to change the video |
| `edit/engine.py` | Draws frames: crop, zoom, colour, stickers, captions |
| `edit/icons.py` | The hand-drawn sticker set and the little instant-photo frames. `python icons.py sheet.png` shows them all |
| `edit/build.py` | Mixes the sound and renders the video |
| `edit/music.py` | Writes the original soundtrack (92 bpm) and plays it with a free sound bank |
| `edit/review.py` | Makes contact sheets for checking a draft |
| `edit/levels.py` | Loudness of every shot |
| `edit/check_captions.py` | Listens to each spoken line in the final mix and compares it with its caption |

## Rebuilding it

Needs Python with `numpy opencv-python pillow soundfile librosa faster-whisper mido`, plus `ffmpeg`, `fluidsynth` and the FluidR3
sound bank. Point `VLOG_ROOT` at a private folder, outside this repository, containing:

- `norm/IMG_xxxx.mkv`: each clip turned upright at 30 frames per second
- `src/`: the photos
- `fonts/`: Inter (`inter500.ttf`, `inter600.ttf`) and Instrument Serif Italic (`serif-italic.ttf`)
- `music/`: made by `python music.py $VLOG_ROOT/music`

```bash
export VLOG_ROOT=/path/to/private/folder
VLOG_SCALE=0.5 python build.py draft   # quick half-size draft
VLOG_SCALE=1   python build.py final   # full 1080x1920
```
