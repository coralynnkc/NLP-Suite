"""Screenshot each pilot into pilot/screenshots/ (ignored by git): python pilot/screenshot.py [name ...]"""

import importlib
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PILOTS = ["sentiment_analysis_pilot", "svo_pilot", "topic_modeling_pilot"]


def shoot(name):
    from PIL import ImageGrab

    module = importlib.import_module(name)
    window = module.build()
    root = window.root
    root.update_idletasks()
    root.geometry("%dx%d+40+40" % (window.width, getattr(window, "height", 0) or root.winfo_reqheight()))
    root.lift()
    root.attributes("-topmost", True)
    for _ in range(10):
        root.update()
        time.sleep(0.1)
    out = os.path.join(HERE, "screenshots", name.replace("_pilot", "") + ("_" + os.environ["NLP_PILOT_PALETTE"] if os.environ.get("NLP_PILOT_PALETTE") else "") + ".png")
    # ImageGrab copies the screen, so another window in front of the pilot ends up in the shot. Check the
    # window's own background at its four corners, and try again (raising it each time) before giving up.
    for attempt in range(5):
        root.lift()
        root.focus_force()
        for _ in range(5):
            root.update()
            time.sleep(0.1)
        full = ImageGrab.grab()
        scale = full.width / root.winfo_screenwidth()
        x, y, w, h = root.winfo_rootx(), root.winfo_rooty(), root.winfo_width(), root.winfo_height()
        shot = full.crop((round(x * scale), round(y * scale), round((x + w) * scale), round((y + h) * scale)))
        if is_own_window(shot, root.cget("fg_color")):
            shot.save(out)
            root.destroy()
            print(out)
            return
        time.sleep(1)
    root.destroy()
    print("SKIPPED " + name + ": another window covers it; nothing saved", file=sys.stderr)


def is_own_window(shot, background):
    """True when the shot's corners are the window's background colour (a window in front would cover them)."""
    if isinstance(background, (list, tuple)):
        background = background[0]
    target = tuple(int(background.lstrip("#")[i : i + 2], 16) for i in (0, 2, 4))
    rgb = shot.convert("RGB")
    inset = 12
    corners = [(inset, inset + 20), (rgb.width - inset, inset + 20), (inset, rgb.height - inset - 20),
               (rgb.width - inset, rgb.height - inset - 20)]
    return all(sum(abs(a - b) for a, b in zip(rgb.getpixel(c), target)) < 24 for c in corners)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "screenshots"), exist_ok=True)
    sys.path.insert(0, HERE)
    names = sys.argv[1:] or PILOTS
    if len(names) > 1:  # one process each: CTk keeps state between roots
        for name in names:
            subprocess.run([sys.executable, __file__, name], check=False)
    else:
        shoot(names[0])
