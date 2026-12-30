# Style Presets

Default style: 3 (Paper Black-White). Presets 1, 2, 4, and 5 remain switchable via `--style`.

Five presets only. No free-form palettes. Every constant below is literal and must be copied verbatim into generated assets.

## Shared timing constants

| Constant | Value |
| --- | --- |
| `FPS` | 30 |
| `DURATION_SECONDS` | 10 |
| `TOTAL_FRAMES` | 300 |
| `SCREEN_COUNT` | 5 |
| `FRAMES_PER_SCREEN` | 60 |
| `CANVAS_WIDTH` | 960 |
| `CANVAS_HEIGHT` | 540 |

Each screen uses `hold_frames + transition_frames = 60`. `transition_frames` is the style's motion budget and `hold_frames` is the quiet hold. Choreography comes from the `--motion` presets below; no clip-path, no uniform linear stepping, and no single shared entrance across all five screens.

## 1. Metro Flat Blue-White

Description: Clean product-launch typography on white with flat blue blocks and a crisp vertical slide.

| Constant | Value |
| --- | --- |
| `bg` | `#FFFFFF` |
| `ink` | `#0B4F9C` |
| `accent` | `#1E88E5` |
| `muted` | `#B8D4F0` |
| `rule` | `#1E88E5` |
| `panel` | `#EAF3FF` |
| `font_stack` | `Arial, Helvetica, sans-serif` |
| `font_kicker` | `18px` |
| `font_headline` | `62px` |
| `font_body` | `28px` |
| `font_index` | `20px` |
| `hold_frames` | 52 |
| `transition_frames` | 8 |
| `rhythm` | `8f motion budget, 52f hold; choreography set by --motion` |

## 2. Dark Blue

Description: Deep midnight-blue motion graphics with soft cyan highlights and a slow drifting fade.

| Constant | Value |
| --- | --- |
| `bg` | `#071A33` |
| `ink` | `#EAF3FF` |
| `accent` | `#38BDF8` |
| `muted` | `#7FA6CC` |
| `rule` | `#163A63` |
| `panel` | `#0E2A4F` |
| `font_stack` | `Arial, Helvetica, sans-serif` |
| `font_kicker` | `18px` |
| `font_headline` | `60px` |
| `font_body` | `26px` |
| `font_index` | `20px` |
| `hold_frames` | 48 |
| `transition_frames` | 12 |
| `rhythm` | `12f motion budget, 48f hold; choreography set by --motion` |

## 3. Paper Black-White

Description: Editorial ink-on-paper minimalism with a stark wipe and generous quiet space.

| Constant | Value |
| --- | --- |
| `bg` | `#F4F1EA` |
| `ink` | `#141414` |
| `accent` | `#141414` |
| `muted` | `#8A857C` |
| `rule` | `#141414` |
| `panel` | `#E7E2D7` |
| `font_stack` | `Georgia, "Times New Roman", serif` |
| `font_kicker` | `17px` |
| `font_headline` | `58px` |
| `font_body` | `26px` |
| `font_index` | `19px` |
| `hold_frames` | 54 |
| `transition_frames` | 6 |
| `rhythm` | `6f motion budget, 54f hold; choreography set by --motion` |

## 4. Terminal Green

Description: Monospace phosphor-green terminal readout with a deterministic step reveal.

| Constant | Value |
| --- | --- |
| `bg` | `#06110A` |
| `ink` | `#33FF66` |
| `accent` | `#A6FFB8` |
| `muted` | `#1B8A3D` |
| `rule` | `#1B8A3D` |
| `panel` | `#0B2113` |
| `font_stack` | `Consolas, "Courier New", monospace` |
| `font_kicker` | `16px` |
| `font_headline` | `50px` |
| `font_body` | `24px` |
| `font_index` | `18px` |
| `hold_frames` | 50 |
| `transition_frames` | 10 |
| `rhythm` | `10f motion budget, 50f hold; choreography set by --motion` |

## 5. High-Contrast Poster

Description: Loud yellow-on-black poster typography with a red bar and an instant snap cut.

| Constant | Value |
| --- | --- |
| `bg` | `#111111` |
| `ink` | `#FFE600` |
| `accent` | `#FF3B30` |
| `muted` | `#FFE600` |
| `rule` | `#FF3B30` |
| `panel` | `#222222` |
| `font_stack` | `Impact, "Arial Black", Arial, sans-serif` |
| `font_kicker` | `20px` |
| `font_headline` | `72px` |
| `font_body` | `30px` |
| `font_index` | `22px` |
| `hold_frames` | 56 |
| `transition_frames` | 4 |
| `rhythm` | `4f motion budget, 56f hold; choreography set by --motion` |

## Motion presets (rhythm constants)

Default motion: 2 (Hard Slide Cut). Presets 1 and 3 remain switchable via `--motion`.

Three motion presets only. All percentages are derived from `TOTAL_FRAMES = 300` (1 frame = 0.3333%). Screen 1 is fully visible from frame 0 so `--poster` always exports a clean opening frame. No `clip-path`, no uniform linear entrance, no shared entrance across all five screens.

### 1. Modern Product Fade

Description: Whole-screen fade-in with an 8px rise and cubic-bezier ease-out, with a short quiet pause between screens.

| Constant | Value |
| --- | --- |
| `kind` | `fade_rise` |
| `easing` | `cubic-bezier(0.22, 1, 0.36, 1)` |
| `exit_easing` | `cubic-bezier(0.4, 0, 1, 1)` |
| `rise_px` | 8 |
| `enter_frames` | `[10, 12, 14, 11, 13]` |
| `exit_frames` | `[4, 4, 5, 4, 5]` |
| `pause_frames` | `[4, 4, 4, 4, 4]` |

### 2. Hard Slide Cut

Description: Whole-screen hard cut with no transition, direct and crisp like flipping slides.

| Constant | Value |
| --- | --- |
| `kind` | `hard_cut` |
| `easing` | `none` |
| `exit_easing` | `none` |
| `rise_px` | 0 |
| `enter_frames` | `[0, 0, 0, 0, 0]` |
| `exit_frames` | `[0, 0, 0, 0, 0]` |
| `pause_frames` | `[0, 0, 0, 0, 0]` |

### 3. Soft Card Scale

Description: Card scales from 0.98 to 1 with a gentle fade-in and a thin eased progress line, the softest rhythm.

| Constant | Value |
| --- | --- |
| `kind` | `card_scale` |
| `easing` | `cubic-bezier(0.16, 1, 0.3, 1)` |
| `exit_easing` | `cubic-bezier(0.4, 0, 1, 1)` |
| `scale_from` | `0.98` |
| `line_easing` | `cubic-bezier(0.4, 0, 0.2, 1)` |
| `enter_frames` | `[18, 20, 16, 22, 18]` |
| `exit_frames` | `[8, 8, 7, 9, 8]` |
| `pause_frames` | `[0, 0, 0, 0, 0]` |
