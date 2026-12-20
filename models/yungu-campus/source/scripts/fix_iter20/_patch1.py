import io
p = r'G:\workplace\westlake\yungu_blend_project\fix_iter20\scripts\build_polys.py'
s = open(p, encoding='utf-8').read()
a = s.index('        if any(math.hypot(p[0] - cx, p[1] - cy) < 10 for p in Lp[:5]):')
b = s.index('    polys.sort(key=lambda p: -p[')
new = '''        if any(math.hypot(p[0] - cx, p[1] - cy) < 10 for p in Lp[:5]):
            pts = Lp
            j = max(range(len(pts)), key=lambda k: (pts[k][0] - pts[0][0]) ** 2 + (pts[k][1] - pts[0][1]) ** 2)
            a1 = dp(pts[:j + 1], 0.6)
            a2 = dp(pts[j:] + [pts[0]], 0.6)
            sp = a1[:-1] + a2[:-1]
            if len(sp) > 3:
                a = poly_area(sp)
                if a > 1.5:
                    polys.append({"pts": [[round(pp[0], 2), round(pp[1], 2)] for pp in sp], "area": round(a, 2)})
'''
s = s[:a] + new + s[b:]
open(p, 'w', encoding='utf-8').write(s)
print('patched ok')
