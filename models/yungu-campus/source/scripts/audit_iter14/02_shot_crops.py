# -*- coding: utf-8 -*-
import os
from PIL import Image
ROOT = r"G:\workplace\westlake\yungu_blend_project"
src = os.path.join(ROOT, "user_screenshot_iter14_library_bridge.png")
im = Image.open(src).convert("RGB")
print(im.size)
crops = {"notch": (330, 470, 720, 700), "steps_left": (0, 380, 560, 520), "right_bridge": (740, 330, 1187, 500), "steps_mid": (380, 380, 760, 520)}
for k, b in crops.items():
    c = im.crop(b); c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    c.save(os.path.join(ROOT, "audit_iter14", "overlays", "shot_" + k + ".png"))
    print(k, b)
