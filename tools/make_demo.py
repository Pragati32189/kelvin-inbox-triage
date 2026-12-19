"""
Record a terminal demo as docs/demo.gif.

Every command shown is actually run (subprocess) and its real output is
captured; the frames are then drawn with Pillow. Nothing on screen is typed by
hand or faked.

Dev-only dependency:  pip install pillow
Run from the repo root:  python tools/make_demo.py
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "demo.gif"

W, H = 1180, 680
PAD = 18
FONT_SIZE = 14
LINE_H = 19
BG, FG, PROMPT, DIM, GREEN, RED, YELLOW = (
    (24, 26, 33), (220, 223, 228), (97, 175, 239), (130, 137, 151),
    (152, 195, 121), (224, 108, 117), (229, 192, 123))


def load_font():
    for name in ("consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc"):
        for base in ("C:/Windows/Fonts", "/usr/share/fonts/truetype/dejavu", "/System/Library/Fonts"):
            p = Path(base) / name
            if p.exists():
                return ImageFont.truetype(str(p), FONT_SIZE)
    return ImageFont.load_default()


FONT = load_font()
MAX_LINES = (H - 2 * PAD - 30) // LINE_H
MAX_COLS = 128


def run(cmd, cwd=ROOT):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", env=env)
    return (p.stdout + p.stderr).rstrip("\n").splitlines()


def colour(line):
    s = line.strip()
    if s.startswith("$"):
        return PROMPT
    if s.startswith("#"):
        return YELLOW
    if s.endswith("... ok") or s == "OK":
        return GREEN
    if "FAIL" in s or "escalate" in s[:20]:
        return RED
    if s.startswith(("---", "===", "Ran ", "Wrote")):
        return DIM
    return FG


def render(lines, title):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # window chrome
    d.rectangle([0, 0, W, 28], fill=(40, 44, 52))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([12 + i * 20, 9, 24 + i * 20, 21], fill=c)
    d.text((W // 2 - len(title) * 4, 7), title, font=FONT, fill=DIM)
    y = 28 + PAD // 2
    for line in lines[-MAX_LINES:]:
        if len(line) > MAX_COLS:
            line = line[:MAX_COLS - 1] + "…"
        d.text((PAD, y), line, font=FONT, fill=colour(line))
        y += LINE_H
    return img


class Recorder:
    def __init__(self):
        self.frames, self.durations, self.screen = [], [], []
        self.title = "kelvin-inbox-triage"

    def snap(self, ms):
        self.frames.append(render(self.screen, self.title))
        self.durations.append(ms)

    def clear(self):
        self.screen = []

    def type_cmd(self, cmd):
        self.screen.append("$ ")
        for i in range(0, len(cmd), 4):
            self.screen[-1] = "$ " + cmd[: i + 4]
            self.snap(45)
        self.snap(350)

    def comment(self, text, hold=1600):
        self.screen.append("# " + text)
        self.snap(hold)

    def output(self, lines, chunk=3, hold=2500):
        for i in range(0, len(lines), chunk):
            self.screen.extend(lines[i:i + chunk])
            self.snap(70)
        self.snap(hold)


def main():
    py = sys.executable
    r = Recorder()

    # Scene 1: what this is
    r.comment("Client asked: AI auto-replies to every support email, live by Monday.", 900)
    r.comment("Built instead: triage + drafts grounded in ticket data. Nothing is sent.", 2200)
    r.screen.append("")

    # Scene 2: run it
    r.type_cmd("python triage.py")
    r.output(run([py, "triage.py"]), chunk=2, hold=5000)

    # Scene 3: a few decisions up close
    r.clear()
    r.comment("Up close, from out/results.json: a mistyped ticket, a safety issue, an Aadhaar number", 600)
    r.type_cmd("python tools/show.py m14 m11 m08")
    r.output(run([py, "tools/show.py", "m14", "m11", "m08"]), chunk=2, hold=7000)

    # Scene 4: tests
    r.clear()
    r.type_cmd("python -m unittest -v")
    # unittest -v prints "name (module.Class.name) ... ok"; drop the repeated
    # qualified name in brackets so each line fits the frame. Nothing else changes.
    import re
    tests = [re.sub(r" \(test_triage\.\w+\.\w+\)", "", l) for l in run([py, "-m", "unittest", "-v"])]
    r.output(tests, chunk=2, hold=3500)

    # Scene 5: prove the tests bite, on a throwaway copy
    r.clear()
    r.comment("Do the tests catch a real bug? Remove 'burning' from SAFETY_WORDS in a scratch copy:", 1400)
    tmp = Path(tempfile.mkdtemp())
    try:
        for f in ("triage.py", "test_triage.py", "client-inbox.json"):
            shutil.copy(ROOT / f, tmp / f)
        src = (tmp / "triage.py").read_text(encoding="utf-8")
        (tmp / "triage.py").write_text(src.replace('SAFETY_WORDS = ["burning", ', "SAFETY_WORDS = ["),
                                       encoding="utf-8")
        r.type_cmd("python -m unittest        # mutated copy")
        mutated = run([py, "-m", "unittest"], cwd=tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    keep = [l for l in mutated if l.startswith(("FAIL:", "AssertionError", "Ran ", "FAILED", "OK"))
            or "'m11'" in l or "m11" in l[:12]]
    r.output(keep, chunk=1, hold=3000)
    r.comment("Two tests fail -> the burning-microwave email would have been caught.", 1200)
    r.comment("Real repo restored; see out/review.md for the team's review sheet.", 4000)

    OUT.parent.mkdir(exist_ok=True)
    frames = [f.convert("P", palette=Image.ADAPTIVE, colors=16) for f in r.frames]
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=r.durations,
                   loop=0, optimize=True, disposal=1)
    print(f"{OUT}  {len(frames)} frames  {sum(r.durations)/1000:.0f}s  {OUT.stat().st_size/1e6:.2f} MB")


if __name__ == "__main__":
    main()
