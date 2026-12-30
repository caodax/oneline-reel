#!/usr/bin/env python3
"""Deterministic single-sentence reel renderer.

Python standard library only. No model calls, no APIs, no network, no browser.
All style and motion constants are copied from references/styles.md.
"""

import argparse
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile

FPS = 30
DURATION_SECONDS = 10
TOTAL_FRAMES = 300
SCREEN_COUNT = 5
FRAMES_PER_SCREEN = 60
CANVAS_WIDTH = 960
CANVAS_HEIGHT = 540

DEFAULT_STYLE = 3
DEFAULT_MOTION = 2

PUNCTUATION = set(",;:.!?\u2014\u2013")
MAX_FRAGMENT_CHARS = 18
MIN_FRAGMENTS = 4
MAX_FRAGMENTS = 6

STYLES = {
    1: {
        "name": "Metro Flat Blue-White",
        "bg": "#FFFFFF",
        "ink": "#0B4F9C",
        "accent": "#1E88E5",
        "muted": "#B8D4F0",
        "rule": "#1E88E5",
        "panel": "#EAF3FF",
        "font_stack": "Arial, Helvetica, sans-serif",
        "font_kicker": 18,
        "font_headline": 62,
        "font_body": 28,
        "font_index": 20,
        "hold_frames": 52,
        "transition_frames": 8,
    },
    2: {
        "name": "Dark Blue",
        "bg": "#071A33",
        "ink": "#EAF3FF",
        "accent": "#38BDF8",
        "muted": "#7FA6CC",
        "rule": "#163A63",
        "panel": "#0E2A4F",
        "font_stack": "Arial, Helvetica, sans-serif",
        "font_kicker": 18,
        "font_headline": 60,
        "font_body": 26,
        "font_index": 20,
        "hold_frames": 48,
        "transition_frames": 12,
    },
    3: {
        "name": "Paper Black-White",
        "bg": "#F4F1EA",
        "ink": "#141414",
        "accent": "#141414",
        "muted": "#8A857C",
        "rule": "#141414",
        "panel": "#E7E2D7",
        "font_stack": 'Georgia, "Times New Roman", serif',
        "font_kicker": 17,
        "font_headline": 58,
        "font_body": 26,
        "font_index": 19,
        "hold_frames": 54,
        "transition_frames": 6,
    },
    4: {
        "name": "Terminal Green",
        "bg": "#06110A",
        "ink": "#33FF66",
        "accent": "#A6FFB8",
        "muted": "#1B8A3D",
        "rule": "#1B8A3D",
        "panel": "#0B2113",
        "font_stack": 'Consolas, "Courier New", monospace',
        "font_kicker": 16,
        "font_headline": 50,
        "font_body": 24,
        "font_index": 18,
        "hold_frames": 50,
        "transition_frames": 10,
    },
    5: {
        "name": "High-Contrast Poster",
        "bg": "#111111",
        "ink": "#FFE600",
        "accent": "#FF3B30",
        "muted": "#FFE600",
        "rule": "#FF3B30",
        "panel": "#222222",
        "font_stack": 'Impact, "Arial Black", Arial, sans-serif',
        "font_kicker": 20,
        "font_headline": 72,
        "font_body": 30,
        "font_index": 22,
        "hold_frames": 56,
        "transition_frames": 4,
    },
}

MOTIONS = {
    1: {
        "name": "Modern Product Fade",
        "kind": "fade_rise",
        "easing": "cubic-bezier(0.22, 1, 0.36, 1)",
        "exit_easing": "cubic-bezier(0.4, 0, 1, 1)",
        "rise_px": 8,
        "enter_frames": [10, 12, 14, 11, 13],
        "exit_frames": [4, 4, 5, 4, 5],
        "pause_frames": [4, 4, 4, 4, 4],
    },
    2: {
        "name": "Hard Slide Cut",
        "kind": "hard_cut",
        "easing": "none",
        "exit_easing": "none",
        "rise_px": 0,
        "enter_frames": [0, 0, 0, 0, 0],
        "exit_frames": [0, 0, 0, 0, 0],
        "pause_frames": [0, 0, 0, 0, 0],
    },
    3: {
        "name": "Soft Card Scale",
        "kind": "card_scale",
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "exit_easing": "cubic-bezier(0.4, 0, 1, 1)",
        "scale_from": 0.98,
        "line_easing": "cubic-bezier(0.4, 0, 0.2, 1)",
        "rise_px": 0,
        "enter_frames": [18, 20, 16, 22, 18],
        "exit_frames": [8, 8, 7, 9, 8],
        "pause_frames": [0, 0, 0, 0, 0],
    },
}


def esc(value):
    return html.escape(value, quote=True)


def normalize(text):
    return " ".join(text.split())


def split_span(sentence, span):
    a, b = span
    if len(sentence[a:b].strip()) <= 10:
        return None
    spaces = [i for i in range(a, b) if sentence[i] == " "]
    if not spaces:
        return None
    mid = (a + b) / 2.0
    pos = min(spaces, key=lambda p: (abs(p - mid), p))
    left, right = (a, pos), (pos + 1, b)
    if not sentence[left[0]:left[1]].strip() or not sentence[right[0]:right[1]].strip():
        return None
    return left, right


def split_fragments(sentence):
    """Pure string rule: punctuation and length only. Returns 4-6 literal substrings."""
    n = len(sentence)
    spans = []
    start = 0
    for i, ch in enumerate(sentence):
        if ch in PUNCTUATION:
            spans.append((start, i + 1))
            start = i + 1
    if start < n:
        spans.append((start, n))
    spans = [(a, b) for a, b in spans if sentence[a:b].strip()]

    changed = True
    while changed:
        changed = False
        for idx, span in enumerate(spans):
            if len(sentence[span[0]:span[1]].strip()) > MAX_FRAGMENT_CHARS:
                parts = split_span(sentence, span)
                if parts:
                    spans[idx:idx + 1] = [parts[0], parts[1]]
                    changed = True
                    break

    while len(spans) < MIN_FRAGMENTS:
        candidates = [
            idx for idx, span in enumerate(spans)
            if len(sentence[span[0]:span[1]].strip()) >= 6
        ]
        if not candidates:
            break
        idx = max(
            candidates,
            key=lambda i: (len(sentence[spans[i][0]:spans[i][1]].strip()), -i),
        )
        parts = split_span(sentence, spans[idx])
        if parts:
            spans[idx:idx + 1] = [parts[0], parts[1]]
        else:
            a, b = spans[idx]
            mid = a + (b - a) // 2
            if mid == a or mid == b:
                break
            spans[idx:idx + 1] = [(a, mid), (mid, b)]

    while len(spans) > MAX_FRAGMENTS:
        pairs = [
            (len(sentence[spans[i][0]:spans[i + 1][1]].strip()), i)
            for i in range(len(spans) - 1)
        ]
        _, idx = min(pairs, key=lambda item: (item[0], item[1]))
        spans[idx:idx + 2] = [(spans[idx][0], spans[idx + 1][1])]

    return [sentence[a:b].strip() for a, b in spans]


def screen_fragments(sentence, fragments):
    count = len(fragments)
    picks = [i * (count - 1) // 3 for i in range(4)]
    return [sentence] + [fragments[i] for i in picks]


def wrap_lines(text, limit, max_lines):
    lines = []
    current = ""
    for word in text.split(" "):
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= limit:
            current += " " + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines[:max_lines]


def text_block(lines, x, first_y, line_height, size, fill, font_stack, weight="400", extra=""):
    out = []
    for idx, line in enumerate(lines):
        y = first_y + idx * line_height
        out.append(
            '    <text x="%d" y="%d" fill="%s" font-family="%s" font-size="%d" font-weight="%s"%s>%s</text>'
            % (x, y, fill, esc(font_stack), size, weight, extra, esc(line))
        )
    return "\n".join(out)


def screen_body(screen_index, style, sentence, fragments_list):
    """Returns animated content for one screen; the base background is drawn separately."""
    s = style
    fragment = fragments_list[screen_index - 1]
    parts = [
        '  <rect x="64" y="64" width="10" height="412" fill="%s"/>' % s["accent"],
        '  <text x="96" y="104" fill="%s" font-family="%s" font-size="%d" letter-spacing="3">ONELINE REEL</text>'
        % (s["muted"], esc(s["font_stack"]), s["font_kicker"]),
        '  <text x="896" y="104" text-anchor="end" fill="%s" font-family="%s" font-size="%d">%02d / 05</text>'
        % (s["muted"], esc(s["font_stack"]), s["font_index"], screen_index),
        '  <rect x="96" y="150" width="768" height="230" fill="%s"/>' % s["panel"],
    ]
    head_size = s["font_headline"]
    if screen_index == 1:
        head_lines = wrap_lines(fragment, 24, 3)
        first_y = 266 if len(head_lines) == 1 else (230 if len(head_lines) == 2 else 196)
    else:
        head_lines = [fragment]
        first_y = 266
    parts.append(
        text_block(
            head_lines, 128, first_y, int(head_size * 1.15), head_size,
            s["ink"], s["font_stack"], "700",
        )
    )
    parts.append('  <line x1="96" y1="412" x2="864" y2="412" stroke="%s" stroke-width="2"/>' % s["rule"])
    for i in range(SCREEN_COUNT):
        fill = s["accent"] if i == screen_index - 1 else s["muted"]
        parts.append('  <rect x="%d" y="440" width="140" height="10" fill="%s"/>' % (96 + i * 156, fill))
    parts.append(
        '  <text x="96" y="486" fill="%s" font-family="%s" font-size="%d">10s / 5 screens</text>'
        % (s["muted"], esc(s["font_stack"]), s["font_kicker"])
    )
    return "\n".join(parts)


def motion_css(motion):
    """Generate per-screen keyframes with easing and no clip-path."""
    kind = motion["kind"]
    blocks = []
    neutral = "opacity: 0; transform: translateY(0px) scale(1);"
    for k in range(1, SCREEN_COUNT + 1):
        start = (k - 1) * 20
        end = k * 20
        hold_end = "%.3f" % (end - 0.001)
        if k == 1:
            body = (
                "  0%%, %s%% { opacity: 1; transform: translateY(0px) scale(1); }\n"
                "  %s%% { %s }\n"
                "  100%% { %s }"
                % (hold_end, end, neutral, neutral)
            )
        elif kind == "hard_cut":
            before = "%.3f" % (start - 0.001)
            tail = "100% { opacity: 0; }" if end == 100 else "%s%%, 100%% { opacity: 0; }" % end
            body = (
                "  0%%, %s%% { opacity: 0; }\n"
                "  %s%% { opacity: 1; }\n"
                "  %s%% { opacity: 1; }\n"
                "  %s"
                % (before, start, hold_end, tail)
            )
        else:
            idx = k - 1
            enter_pct = motion["enter_frames"][idx] / 3.0
            exit_pct = motion["exit_frames"][idx] / 3.0
            pause_pct = motion["pause_frames"][idx] / 3.0
            visible_at = "%.4f" % (start + enter_pct)
            fade_at = "%.4f" % (end - exit_pct - pause_pct)
            off_at = "%.4f" % (end - pause_pct)
            if kind == "fade_rise":
                frm = (
                    "opacity: 0; transform: translateY(%dpx) scale(1); animation-timing-function: %s;"
                    % (motion["rise_px"], motion["easing"])
                )
            else:
                frm = (
                    "opacity: 0; transform: translateY(0px) scale(%.2f); animation-timing-function: %s;"
                    % (motion["scale_from"], motion["easing"])
                )
            to = "opacity: 1; transform: translateY(0px) scale(1); animation-timing-function: linear;"
            hold = (
                "opacity: 1; transform: translateY(0px) scale(1); animation-timing-function: %s;"
                % motion["exit_easing"]
            )
            body = (
                "  0%%, %s%% { %s }\n"
                "  %s%% { %s }\n"
                "  %s%% { %s }\n"
                "  %s%% { %s }\n"
                "  100%% { %s }"
                % (start, frm, visible_at, to, fade_at, hold, off_at, neutral, neutral)
            )
        blocks.append("@keyframes screen-%d {\n%s\n}" % (k, body))
    rules = "\n".join(
        ".screen-%d { animation: screen-%d 10s linear infinite; transform-origin: 480px 265px; }" % (k, k)
        for k in range(1, SCREEN_COUNT + 1)
    )
    if kind == "card_scale":
        rules += (
            "\n@keyframes motion-line {\n"
            "  0%% { transform: scaleX(0); }\n"
            "  100%% { transform: scaleX(1); }\n"
            "}\n"
            ".motion-line { transform-origin: 96px 524px; "
            "animation: motion-line 10s %s infinite; }" % motion["line_easing"]
        )
    return "\n".join(blocks) + "\n" + rules


def build_html(style, sentence, fragments_list, motion):
    groups = []
    for k in range(1, SCREEN_COUNT + 1):
        groups.append(
            '  <g class="screen screen-%d">\n%s\n  </g>'
            % (k, screen_body(k, style, sentence, fragments_list))
        )
    if motion["kind"] == "card_scale":
        groups.append(
            '  <rect class="motion-line" x="96" y="524" width="768" height="2" fill="%s"/>' % style["accent"]
        )
    return (
        "<!DOCTYPE html>\n"
        "<html lang=\"en\">\n"
        "<head>\n"
        "<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        "<title>Oneline Reel</title>\n"
        "<style>\n"
        "html, body { margin: 0; padding: 0; background: %s; height: 100%%; display: grid; place-items: center; }\n"
        "svg { width: min(100vw, 960px); height: auto; display: block; }\n"
        "%s"
        "</style>\n"
        "</head>\n"
        "<body>\n"
        "<svg viewBox=\"0 0 960 540\" role=\"img\" aria-label=\"Oneline Reel\">\n"
        '  <rect x="0" y="0" width="960" height="540" fill="%s"/>\n'
        "%s\n"
        "</svg>\n"
        "</body>\n"
        "</html>\n"
        % (style["bg"], motion_css(motion), style["bg"], "\n".join(groups))
    )


def ease_out_cubic(t):
    return 1.0 - (1.0 - t) ** 3


def ease_in_cubic(t):
    return t ** 3


def ease_smooth(t):
    return t * t * (3.0 - 2.0 * t)


def frame_state(motion, screen_index, local_frame):
    """Deterministic frame state for poster and MP4 rendering."""
    kind = motion["kind"]
    if kind == "hard_cut" or screen_index == 1:
        return 1.0, 0.0, 1.0
    idx = screen_index - 1
    enter = motion["enter_frames"][idx]
    exit_frames = motion["exit_frames"][idx]
    pause = motion["pause_frames"][idx]
    if local_frame < enter:
        e = ease_out_cubic(local_frame / float(enter))
        if kind == "fade_rise":
            return e, motion["rise_px"] * (1.0 - e), 1.0
        scale = motion["scale_from"] + (1.0 - motion["scale_from"]) * e
        return e, 0.0, scale
    if local_frame >= FRAMES_PER_SCREEN - pause:
        return 0.0, 0.0, 1.0
    exit_start = FRAMES_PER_SCREEN - pause - exit_frames
    if local_frame >= exit_start:
        t = (local_frame - exit_start) / float(exit_frames)
        return 1.0 - ease_in_cubic(t), 0.0, 1.0
    return 1.0, 0.0, 1.0


def build_frame_svg(style, sentence, fragments_list, frame_index, motion):
    k = frame_index // FRAMES_PER_SCREEN + 1
    local = frame_index % FRAMES_PER_SCREEN
    opacity, dy, scale = frame_state(motion, k, local)
    inner = screen_body(k, style, sentence, fragments_list)
    attr = ' opacity="%.4f"' % opacity
    if dy:
        attr += ' transform="translate(0 %.2f)"' % dy
    if scale != 1.0:
        attr += ' transform="translate(480 265) scale(%.4f) translate(-480 -265)"' % scale
    extra = ""
    if motion["kind"] == "card_scale":
        line_w = 768.0 * ease_smooth(min(1.0, frame_index / float(TOTAL_FRAMES - 1)))
        extra = '\n  <rect x="96" y="524" width="%.2f" height="2" fill="%s"/>' % (line_w, style["accent"])
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 540" width="960" height="540">\n'
        '  <rect x="0" y="0" width="960" height="540" fill="%s"/>\n'
        '<g%s>\n%s\n</g>%s\n'
        '</svg>\n' % (style["bg"], attr, inner, extra)
    )


def export_mp4(style, sentence, fragments_list, motion, output_path):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ffmpeg not found locally; skipping MP4 export.")
        return False
    try:
        with tempfile.TemporaryDirectory(prefix="oneline_reel_") as tmp:
            for frame_index in range(TOTAL_FRAMES):
                path = os.path.join(tmp, "frame_%04d.svg" % (frame_index + 1))
                with open(path, "w", encoding="utf-8", newline="\n") as fh:
                    fh.write(build_frame_svg(style, sentence, fragments_list, frame_index, motion))
            cmd = [
                ffmpeg, "-hide_banner", "-loglevel", "error",
                "-framerate", str(FPS),
                "-i", os.path.join(tmp, "frame_%04d.svg"),
                "-frames:v", str(TOTAL_FRAMES),
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-y", output_path,
            ]
            result = subprocess.run(cmd, capture_output=True)
            if result.returncode != 0:
                print("ffmpeg export failed; skipping MP4.")
                return False
    except OSError:
        print("ffmpeg export unavailable; skipping MP4.")
        return False
    return True


def read_sentence(args):
    if args.text is not None:
        raw = args.text
    elif args.input is not None:
        with open(args.input, "r", encoding="utf-8") as fh:
            raw = fh.read()
    else:
        with open("INPUT.md", "r", encoding="utf-8") as fh:
            raw = fh.read()
    for line in raw.splitlines():
        stripped = normalize(line)
        if stripped:
            return stripped
    raise ValueError("Input contains no sentence.")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Render a deterministic 10-second, 5-screen clip from one sentence."
    )
    parser.add_argument("--text", help="One sentence passed on the command line.")
    parser.add_argument("--input", help="Path to a UTF-8 text file containing one sentence.")
    parser.add_argument(
        "--style", type=int, choices=sorted(STYLES), default=DEFAULT_STYLE,
        help="Style preset number 1-5 (default: 3, Paper Black-White).",
    )
    parser.add_argument(
        "--motion", type=int, choices=sorted(MOTIONS), default=DEFAULT_MOTION,
        help="Motion preset number 1-3 (default: 2, Hard Slide Cut).",
    )
    parser.add_argument("--poster", action="store_true", help="Export the first frame to assets/preview.svg.")
    parser.add_argument("--mp4", action="store_true", help="Export reel.mp4 using local ffmpeg if available.")
    parser.add_argument("--json", action="store_true", help="Print index/fragment/frames per screen as JSON.")
    args = parser.parse_args(argv)

    try:
        sentence = read_sentence(args)
    except (OSError, ValueError) as exc:
        print("Input error: %s" % exc, file=sys.stderr)
        return 2

    style = STYLES[args.style]
    motion = MOTIONS[args.motion]
    fragments = split_fragments(sentence)
    screens = screen_fragments(sentence, fragments)

    html_text = build_html(style, sentence, screens, motion)
    with open("reel.html", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html_text)

    if args.poster:
        os.makedirs("assets", exist_ok=True)
        with open(os.path.join("assets", "preview.svg"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(build_frame_svg(style, sentence, screens, 0, motion))

    if args.mp4:
        export_mp4(style, sentence, screens, motion, "reel.mp4")

    if args.json:
        payload = [
            {"index": idx + 1, "fragment": fragment, "frames": FRAMES_PER_SCREEN}
            for idx, fragment in enumerate(screens)
        ]
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
