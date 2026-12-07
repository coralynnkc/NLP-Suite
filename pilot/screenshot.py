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
    full = ImageGrab.grab()
    scale = full.width / root.winfo_screenwidth()
    x, y, w, h = root.winfo_rootx(), root.winfo_rooty(), root.winfo_width(), root.winfo_height()
    out = os.path.join(HERE, "screenshots", name.replace("_pilot", "") + ("_" + os.environ["NLP_PILOT_PALETTE"] if os.environ.get("NLP_PILOT_PALETTE") else "") + ".png")
    full.crop((round(x * scale), round(y * scale), round((x + w) * scale), round((y + h) * scale))).save(out)
    root.destroy()
    print(out)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "screenshots"), exist_ok=True)
    sys.path.insert(0, HERE)
    names = sys.argv[1:] or PILOTS
    if len(names) > 1:  # one process each: CTk keeps state between roots
        for name in names:
            subprocess.run([sys.executable, __file__, name], check=False)
    else:
        shoot(names[0])
