# -*- coding: utf-8 -*-
"""usage: make_pair.py <before_work> <after_work> <outprefix> x0 y0 x1 y1 [res] [bridge] [title]"""
import subprocess, sys, os
ROOT = r"G:\workplace\westlake\yungu_blend_project"
FIX = os.path.join(ROOT, "fix_iter4")
PY = r"C:\Users\Administrator\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
before, after, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
box = sys.argv[4:8]
res = sys.argv[8] if len(sys.argv) > 8 else "0.25"
bridge = sys.argv[9] if len(sys.argv) > 9 else ""
title = sys.argv[10] if len(sys.argv) > 10 else ""
for tag, wd in (("before", before), ("after", after)):
    out = os.path.join(FIX, "overlays", "%s_%s.png" % (prefix, tag))
    cmd = [PY, os.path.join(FIX, "scripts", "overlay_region.py"), wd, out] + box + [res, bridge, "%s %s" % (title, tag)]
    subprocess.run(cmd, check=False)
