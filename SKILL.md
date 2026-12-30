---
name: oneline-reel
description: Use when turning a single sentence into a short deterministic self-contained animation clip.
---

# Oneline Reel

Turn one user sentence into 5 fixed screens (10 seconds) of deterministic, self-contained HTML animation, plus an optional poster SVG and optional MP4.

## Inputs

- `--text "..."` — one sentence passed on the command line.
- `--input <path>` — read the sentence from a UTF-8 text file.
- Neither `--text` nor `--input` — read `./INPUT.md` in the current working directory.
- `--style <1-5>` — optional. Default is 3 (Paper Black-White); presets 1, 2, 4, and 5 remain switchable.

## Procedure

1. Read `references/styles.md`. Use style 3 unless the user names another number 1-5. Never invent colors, font sizes, or timing.
2. Run `python3 scripts/render.py --text "<sentence>"` (or `--input <path>`, or omit both to read `./INPUT.md`). Add `--style <1-5>` to override the default. This writes `reel.html` in the working directory.
3. Add `--poster` to export the first frame to `assets/preview.svg`.
4. Add `--json` to print one JSON object per screen with `index`, `fragment`, and `frames`.
5. Add `--mp4` to attempt `reel.mp4` via the locally installed `ffmpeg` only. If `ffmpeg` is absent, log one English line and skip; never install anything.
6. Report the generated paths and whether the MP4 was produced.

## Fragmentation rules

- Split on punctuation and length only. Use the deterministic rules in `scripts/render.py`.
- Produce 4-6 fragments from literal substrings of the input.
- Never call a model, an API, or a network service.
- Never rephrase, expand, summarize, or invent content.

## Output contract

- `reel.html`: one file, inline CSS plus inline SVG, 10 seconds, 5 screens, double-click playable in a browser.
- `assets/preview.svg`: first frame, same style constants as `reel.html`.
- `reel.mp4`: optional, only when local `ffmpeg` succeeds.
- Byte-identical output for identical input and style.

## Self-check (run before reporting done)

- [ ] Run the same command twice; compare SHA-256 of `reel.html` and `assets/preview.svg`.
- [ ] Confirm `reel.html` contains no `http` substring and no external `src`, `href`, `@import`, or `url(`.
- [ ] Confirm `--json` output has `index`, `fragment`, and `frames` on every entry.
- [ ] Confirm every fragment is a literal substring of the input sentence.
- [ ] Confirm all color, font-size, hold-frame, and rhythm values come from `references/styles.md`.
- [ ] Confirm `reel.html` uses 5 screens and a 10-second total duration.
- [ ] Confirm no third-party Python packages, model calls, API calls, or browser launches.
- [ ] State plainly whether `reel.mp4` was created.

## Anti-list (never do these)

- No network requests, external fonts, external images, CDN links, or remote URLs.
- No randomness, random seeds, timestamps, UUIDs, or wall-clock values in output.
- No model inference, prompt rewriting, or semantic paraphrasing.
- No music, audio, 3D, WebGL, or canvas effects.
- No custom palettes beyond the 5 presets in `references/styles.md`.
- No ffmpeg installation, package installation, or browser automation.
- No absolute filesystem paths embedded in generated files.
