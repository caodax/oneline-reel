"""Minimal stdlib tests for scripts/render.py."""

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "render.py")
SAMPLE = "Small steps, repeated daily, quietly change everything."

spec = importlib.util.spec_from_file_location("oneline_render", SCRIPT)
render = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render)


def run_render(args, cwd):
    return subprocess.run(
        [sys.executable, SCRIPT] + args,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


class RenderTests(unittest.TestCase):
    def test_determinism(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for folder in (a, b):
                result = run_render(["--style", "1", "--text", SAMPLE, "--poster"], folder)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(sha256(os.path.join(a, "reel.html")), sha256(os.path.join(b, "reel.html")))
            self.assertEqual(
                sha256(os.path.join(a, "assets", "preview.svg")),
                sha256(os.path.join(b, "assets", "preview.svg")),
            )

    def test_html_has_no_external_references(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run_render(["--style", "2", "--text", SAMPLE], folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            with open(os.path.join(folder, "reel.html"), encoding="utf-8") as fh:
                html = fh.read()
            self.assertNotIn("http", html)
            for token in ("src=", "href=", "@import", "url("):
                self.assertNotIn(token, html)

    def test_json_fields(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run_render(["--style", "3", "--text", SAMPLE, "--json"], folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(len(payload), 5)
            for idx, entry in enumerate(payload, 1):
                self.assertEqual(set(entry.keys()), {"index", "fragment", "frames"})
                self.assertEqual(entry["index"], idx)
                self.assertEqual(entry["frames"], 60)
                self.assertIn(entry["fragment"], SAMPLE)

    def test_fragment_rules(self):
        samples = [
            SAMPLE,
            "Good tools disappear into the work and leave only momentum.",
            "Ship the small thing today, refine it tomorrow, and keep the loop honest.",
        ]
        for sentence in samples:
            fragments = render.split_fragments(sentence)
            self.assertGreaterEqual(len(fragments), 4)
            self.assertLessEqual(len(fragments), 6)
            for fragment in fragments:
                self.assertIn(fragment, sentence)

    def test_all_styles_selectable_and_default_is_3(self):
        with tempfile.TemporaryDirectory() as folder:
            default = run_render(["--text", SAMPLE], folder)
            self.assertEqual(default.returncode, 0, default.stderr)
            with open(os.path.join(folder, "reel.html"), encoding="utf-8") as fh:
                default_html = fh.read()
            outputs = []
            for style in range(1, 6):
                result = run_render(["--style", str(style), "--text", SAMPLE], folder)
                self.assertEqual(result.returncode, 0, result.stderr)
                with open(os.path.join(folder, "reel.html"), encoding="utf-8") as fh:
                    outputs.append(fh.read())
            self.assertEqual(len(set(outputs)), 5)
            self.assertEqual(default_html, outputs[2])
            self.assertEqual(outputs[0].count('<g class="screen screen-'), 5)


if __name__ == "__main__":
    unittest.main()
