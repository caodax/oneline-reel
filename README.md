# Oneline Reel

One sentence in. A clip your README can actually show.

![Oneline Reel preview](assets/preview.svg)

`oneline-reel` is a standard Agent Skill package that turns one user sentence into a fixed 10-second, 5-screen animation. The core renderer is a single Python standard-library file with zero third-party dependencies. It makes no model calls, no API calls, no network requests, and launches no browser.

## Install

Copy the entire `oneline-reel/` folder into your agent's skills directory (for example `<agent-home>/skills/oneline-reel/`). Keep `SKILL.md`, `scripts/`, `references/`, `examples/`, and `assets/` together so the agent can read the skill instructions and style constants.

## Usage

Run from any working directory using the absolute path to `scripts/render.py`:

```sh
python3 <skills-dir>/oneline-reel/scripts/render.py --text "Small steps, repeated daily, quietly change everything."
python3 <skills-dir>/oneline-reel/scripts/render.py --input ./INPUT.md --style 2
python3 <skills-dir>/oneline-reel/scripts/render.py --text "Good tools disappear into the work." --poster --json --mp4
```

Flags:

| Flag | Behavior |
| --- | --- |
| `--text "..."` | Pass one sentence directly on the command line. |
| `--input <path>` | Read the first non-empty line from a UTF-8 text file. |
| neither | Read `./INPUT.md` in the current working directory. |
| `--style <1-5>` | Select a preset from `references/styles.md`. Default is `3`. |
| `--poster` | Export the first frame to `assets/preview.svg` in the current working directory. |
| `--mp4` | Export `reel.mp4` via local `ffmpeg` if present; otherwise print one English line and skip. |
| `--json` | Print one JSON object per screen with fixed fields `index`, `fragment`, and `frames`. |

Outputs are written to the current working directory: `reel.html`, optionally `assets/preview.svg` and `reel.mp4`.

`reel.html` is one self-contained file with inline CSS and inline SVG. Double-click it in a browser to play the 10-second loop; no server, external font, or external image is required.

## Styles

All constants (colors, font-size hierarchy, hold frames, transition frames, rhythm) live in `references/styles.md`. No free-form palettes are allowed.

| Number | Name | Description |
| --- | --- | --- |
| 1 | Metro Flat Blue-White | Clean product-launch typography on white with flat blue blocks and a crisp vertical slide. |
| 2 | Dark Blue | Deep midnight-blue motion graphics with soft cyan highlights and a slow drifting fade. |
| 3 | Paper Black-White (default) | Editorial ink-on-paper minimalism with a stark wipe and generous quiet space. |
| 4 | Terminal Green | Monospace phosphor-green terminal readout with a deterministic step reveal. |
| 5 | High-Contrast Poster | Loud yellow-on-black poster typography with a red bar and an instant snap cut. |

Switch with `--style 1`, `--style 2`, `--style 3`, `--style 4`, or `--style 5`. Style 3 is the default; the other four remain fully switchable.

## Determinism

- Sentence splitting uses punctuation and length rules only, returning 4-6 literal substrings. No model, no API, no semantic inference, no paraphrasing, no added content.
- No randomness, random seeds, timestamps, UUIDs, or wall-clock values appear in generated files.
- Identical input sentence and style produce byte-identical `reel.html` and `assets/preview.svg` (verified by SHA-256).
- Timing is fixed at 30 fps, 300 frames, 5 screens of 60 frames each, 10 seconds total.

## MP4 and ffmpeg

`--mp4` is optional. The renderer checks for a locally installed `ffmpeg` binary and, if found, rasterizes the same deterministic frames to H.264 `reel.mp4`. If `ffmpeg` is absent, it prints `ffmpeg not found locally; skipping MP4 export.` and skips. It never installs `ffmpeg` and never adds a Python dependency for video encoding. The HTML and poster SVG always work without `ffmpeg`.

## Agent integration

Paste this block into your agent's `SKILL.md` or task prompt:

```sh
python3 <skills-dir>/oneline-reel/scripts/render.py \
  --text "<user sentence>" \
  --style 3 \
  --poster \
  --json \
  --mp4
```

Read the `--json` output to get the 5 screen entries (`index`, `fragment`, `frames`), then report the generated `reel.html`, `assets/preview.svg`, and whether `reel.mp4` was created. Change `--style` to 1-5 when the user requests a different preset; never invent colors or timing outside `references/styles.md`.

Works with metro-ui-skill: pair this skill's flat blue-white preset (style 1) with metro-ui-skill layouts when a product-launch reel should match a Metro-style interface.

## 中文说明

`oneline-reel` 是一个给 coding agent 用的标准 Skill 包：把用户随手写的一句话，按纯字符串规则拆成 4 到 6 个原文片段，固定排成 5 屏、10 秒的短片，并产出可直接双击播放的单文件 HTML、可贴进 README 的首帧封面图，以及可选的 MP4。

把整个 `oneline-reel/` 文件夹放进 agent 的 skills 目录即可使用，保持 `SKILL.md`、脚本、风格常量与示例文件在同一目录。核心脚本只依赖 Python 标准库，不调用模型或 API、不联网、不启动浏览器，也没有任何第三方包。

常用参数：`--text` 直接传一句话，`--input` 从文本文件读取，两者都不传时读取当前目录的 `./INPUT.md`；`--style 1` 到 `--style 5` 切换风格，默认是第 3 种纸感黑白；`--poster` 导出首帧 `assets/preview.svg`；`--json` 输出每屏的 `index`、`fragment`、`frames` 供 agent 读取；`--mp4` 在检测到本机已有 ffmpeg 时导出 `reel.mp4`，没有就打印一行英文说明并跳过，绝不安装。

确定性保证：拆句只看标点和长度，不改写、不扩写、不编内容；不使用随机数、时间戳或外部字体图片；同一句话配同一风格，两次生成的文件逐字节一致，可以用 SHA-256 校验。

MP4 取舍：为了保证零依赖，MP4 是可选产物，只复用本机现成的 ffmpeg；没有 ffmpeg 时 HTML 和封面图照常可用，不为了视频破坏零依赖约束。

## Publishing metadata (not yet published)

- Repo name: `oneline-reel`
- Description: `An agent skill that turns a single sentence into a deterministic self-contained animation clip, with a poster frame and optional MP4.`
- Topics: `agent-skills, motion-design, single-file-html, deterministic, changelog, no-dependencies`
- Visibility: `public`
- Repository: https://github.com/caodax/oneline-reel
