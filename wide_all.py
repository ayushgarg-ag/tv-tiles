"""All text folders as landscape tiles + text-free hero backdrops + transparent title logos.

  <collection>-wide/<name>.jpg   960x540 tile (name baked in)
  hero/<collection>/<name>.jpg   1600x900 hero backdrop, no text
  logo/<collection>/<name>.png   880x400 transparent title logo (Nuvio shows it left of the hero)
Run:  python3 wide_all.py <out_dir> [preview]
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import cool_tiles as ct
import wide_tiles as wt
from wide_tiles import W, H, mkfont, frame, drop, fit_lines
from cool_tiles import gradient, glow_blobs, screen, over, rgb, img, arr, tex_stars, vignette, grain, apply, BEBAS, OSWALD

D = dict(ct.D)
D['Hindi Movies'] = D['Movies']
D['Hindi Shows'] = D['Shows']
D['Punjabi Movies'] = ('#166534', '#a16207', [('rays', '#fde047', .5, 1.15, 20, 45), ('sparkle', '#fde68a'), ('bokeh', ['#facc15', '#4ade80'], 72, 12, 10)], 'movie', '#fef9c3', {})
D['Punjabi Shows'] = ('#15803d', '#14532d', [('half', '#bbf7d0', 24, 40)], 'device-tv-old', '#f0fdf4', {})

# preview-only designs (Sports, Awards, Kids) -- not applied yet
P = {
 'Today': ('#7f1d1d', '#1c1917', [('rays', '#f87171', .5, 1.15, 22, 35)], 'calendar-event', '#fecaca', {}),
 'American Football': ('#14532d', '#052e16', [('grid', '#166534', False)], 'ball-american-football', '#fde68a', {}),
 'Basketball': ('#9a3412', '#431407', [('half', '#fdba74', 24, 40)], 'ball-basketball', '#fed7aa', {}),
 'Cricket': ('#065f46', '#022c22', [('rays', '#6ee7b7', .5, 1.15, 20, 30)], 'cricket', '#ecfdf5', {}),
 'Soccer': ('#166534', '#14532d', [('spot', '#dcfce7')], 'ball-football', '#ffffff', {}),
 'Tennis': ('#3f6212', '#1a2e05', [('rays', '#d9f99d', .5, 1.15, 18, 30)], 'ball-tennis', '#ecfccb', {}),
 'Fight (UFC, Boxing)': ('#450a0a', '#0c0a09', [('spot', '#fecaca')], 'karate', '#fca5a5', {}),
 'Motor Sports': ('#1f2937', '#030712', [('scan', 25, ['#ef4444', '#f8fafc'])], 'steering-wheel', '#f87171', {}),
 'Baseball': ('#6b3f1d', '#2a160a', [('half', '#e7c9a0', 24, 30)], 'ball-baseball', '#fff7ed', {'alpha': .7}),
 'Hockey': ('#0c4a6e', '#082f49', [('snow',)], 'snowflake', '#e0f2fe', {}),
 'Live': ('#7f1d1d', '#0c0a09', [('scan', 25, ['#ef4444'])], 'broadcast', '#fca5a5', {}),
 'Favorites': ('#312e81', '#0b0a1f', [('rays', '#fcd34d', .5, 1.15, 22, 32), ('sparkle', '#fde68a')], 'stars', '#fcd34d', {}),
 'More Sports': ('#1e3a8a', '#0f172a', [('rays', '#93c5fd', .5, 1.15, 22, 30)], 'scoreboard', '#dbeafe', {}),
 'Golf': ('#14532d', '#052e16', [('rays', '#86efac', .5, 1.15, 20, 22)], 'golf', '#fef08a', {'alpha': .85, 'stroke': 1.6}),
 'Oscars': ('#422006', '#0c0a09', [('spot', '#fde68a'), ('sparkle', '#fbbf24')], 'award', '#fcd34d', {}),
 'Emmys': ('#1c1917', '#3f2d05', [('rays', '#fbbf24', .5, 1.15, 22, 30)], 'trophy', '#fde68a', {}),
 'Golden Globes': ('#451a03', '#0c0a09', [('bokeh', ['#fbbf24', '#f59e0b'], 34, 14, 10)], 'world', '#fde68a', {}),
 'BAFTA': ('#1e1b4b', '#0b0a1f', [('spot', '#fde68a')], 'masks-theater', '#fcd34d', {}),
 'Cannes': ('#7f1d1d', '#1c0606', [('spot', '#fecaca')], 'movie', '#fde68a', {}),
 'Kids TV': D['Kids TV'] if 'Kids TV' in D else None, 'Animated Movies': D['Animated Movies'] if 'Animated Movies' in D else None,
}
D.update({k: v for k, v in P.items() if v})

COLL = {  # collection -> (folder dir, [folder titles in file order are read from JSON; this is just the set])
    '🎭 Genres': 'genres', '✨ Themes': 'themes', '🕰️ Decades': 'decades', '🎙️ Comedy & Talk': 'comedy-talk',
    '🎲 Unscripted': 'unscripted', '📖 True Stories': 'true-stories', '🇮🇳 Hindi & Punjabi': 'hindi-punjabi',
    '🏟️ Sports': 'sports', '👶 Kids': 'kids',
}
slug = ct.slug


# ---------------- tile (title left, icon right) ----------------
def title_lines(t, maxw, size=140):
    """One line if short; else the most balanced 2- (or 3-) line split that fits at full size."""
    f = mkfont(BEBAS, size); w = t.split()
    if len(w) == 1: return [t], min(size, int(size * maxw * 1.15 / f.getlength(t)))
    if f.getlength(t) <= maxw * .8: return [t], size
    cands = [[' '.join(w[:i]), ' '.join(w[i:])] for i in range(1, len(w))]
    cands += [[' '.join(w[:i]), ' '.join(w[i:j]), ' '.join(w[j:])] for i in range(1, len(w)) for j in range(i + 1, len(w))]
    def score(ls):
        m = max(f.getlength(l) for l in ls); return (m <= maxw, -len(ls), -m)
    ls = max(cands, key=score); m = max(f.getlength(l) for l in ls)
    return ls, (size if m <= maxw else int(size * maxw / m))

def art(name, w, h, icon_kw):
    c1, c2, tex, ic, icol, kw = D[name]
    im = gradient(w, h, c1, c2)
    for t in tex: im = apply(im, t)
    kw = dict(kw); kw.pop('pos', None); kw.pop('size', None); rot = kw.pop('rot', -12)
    k = dict(kw); k.update(icon_kw)
    k.setdefault('rot', rot)
    return ct.hero(im, ic, icol, **k)

def icon_tile(name):
    im = vignette(art(name, W, H, dict(size=.62, pos=(.76, .52))), .4)
    sm = Image.new('L', (W, H), 0); ImageDraw.Draw(sm).rectangle([0, 0, W * .62, H], fill=150)
    im = over(im, (0, 0, 0), sm.filter(ImageFilter.GaussianBlur(90)))
    lines, s = title_lines(name.upper(), W * .6)
    f = mkfont(BEBAS, s); lh = s * .92; y0 = H / 2 - lh * len(lines) / 2
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for i, l in enumerate(lines): d.text((W * .07, y0 + i * lh), l, font=f, fill=255, anchor='lt')
    im = over(drop(im, m, s * .09, .9, 4), (255, 255, 255), m)
    return grain(frame(im), 3)


# ---------------- hero (no text) ----------------
HW, HH = 1600, 900
def up(im): return im.resize((HW, HH), Image.LANCZOS)

def icon_hero(name):
    # drawn at tile scale so textures keep their size, then enlarged; the hero box crops top/bottom
    # and fades the left, so the icon sits right of centre and a bit high
    im = art(name, W, H, dict(size=.36, pos=(.64, .45), alpha=.8))
    return grain(up(vignette(im, .35)), 2)

def decade_hero(k):
    if k == '1970s': im = wt.a1970s(W, H, by=.36)
    elif k == '1980s': return grain(wt.a1980s(HW, HH, sun_x=.6, hz=.66), 3)
    elif k == '1990s':
        im = wt.a1990s(W, H); hud = mkfont(BEBAS, 48); d = ImageDraw.Draw(im)
        tri = Image.new('L', (W, H), 0); ImageDraw.Draw(tri).polygon([(W * .55, H * .28), (W * .55, H * .62), (W * .7, H * .45)], fill=255)
        for col, dx in (('#ff0040', -6), ('#00e5ff', 6)):
            sh = Image.new('L', (W, H), 0); sh.paste(tri, (dx, 0)); im = screen(im, Image.merge('RGB', [sh.point(lambda v, c=c: v * c // 255) for c in rgb(col)]))
        im = over(im, (240, 240, 240), tri)
        d = ImageDraw.Draw(im); d.text((W * .42, H * .2), 'PLAY', font=hud, fill=(235, 235, 235)); d.text((W * .96, H * .78), 'SP  0:19:90', font=hud, fill=(235, 235, 235), anchor='rd')
        im = vignette(im, .5)
    elif k == '2000s': im = wt.a2000s(W, H)
    elif k == '2010s':
        im = wt.a2010s(W, H); m = Image.new('L', (W, H), 0)
        cx, cy, r = W * .62, H * .45, H * .26
        ImageDraw.Draw(m).polygon([(cx + r * math.cos(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else .45), cy + r * math.sin(math.radians(-90 + i * 36)) * (1 if i % 2 == 0 else .45)) for i in range(10)], outline=255, width=7)
        im = over(im, (255, 60, 180), m.filter(ImageFilter.GaussianBlur(26)).point(lambda v: min(255, v * 3)))
        im = over(im, (255, 120, 215), m.filter(ImageFilter.GaussianBlur(4)))
        im = vignette(over(im, (255, 235, 250), m), .5)
    else: im = wt.a2020s(W, H)
    return grain(up(im), 2)


# ---------------- transparent logos ----------------
LW, LH, PAD = 880, 400, 24
class Layer:
    """Premultiplied RGBA canvas for glows and fills."""
    def __init__(s): s.P = np.zeros((LH, LW, 3), np.float32); s.A = np.zeros((LH, LW), np.float32)
    def add(s, mask, color, k=1.0):
        ma = np.clip(arr(mask) / 255 * k, 0, 1)
        c = np.array(rgb(color), np.float32) if isinstance(color, str) else color
        if c.ndim == 1: c = np.broadcast_to(c, (LH, LW, 3))
        s.P = s.P * (1 - ma[..., None]) + c * ma[..., None]; s.A = s.A * (1 - ma) + ma
    def image(s):
        A = np.maximum(s.A, 1e-6)[..., None]
        return Image.fromarray(np.dstack([np.clip(s.P / A, 0, 255), np.clip(s.A * 255, 0, 255)]).astype(np.uint8), 'RGBA')

def text_masks(lines, font_path, upper=True):
    """Fit 1-2 lines into the logo box; returns the text mask, line height and font."""
    big = 400; f = mkfont(font_path, big)
    widths = [f.getlength(l) for l in lines]; lh = big * (1.0 if font_path == BEBAS else 1.25)
    s = min((LW - 2 * PAD) / max(widths), (LH - 2 * PAD) / (lh * len(lines) - (lh - big * .8)))
    size = min(int(big * s), 250 if font_path == BEBAS else 230); f = mkfont(font_path, size); lh = size * (.95 if font_path == BEBAS else 1.15)
    m = Image.new('L', (LW, LH), 0); d = ImageDraw.Draw(m); y0 = LH / 2 - lh * (len(lines) - 1) / 2
    for i, l in enumerate(lines): d.text((PAD, y0 + i * lh), l, font=f, fill=255, anchor='lm')
    bb = m.getbbox(); out = Image.new('L', (LW, LH), 0); out.paste(m.crop(bb), (PAD, (LH - (bb[3] - bb[1])) // 2))
    return out

def vgrad(top, bottom, stops=None):
    yy = np.linspace(0, 1, LH)[:, None, None]
    return np.broadcast_to(np.array(rgb(top), np.float32) * (1 - yy) + np.array(rgb(bottom), np.float32) * yy, (LH, LW, 3)).copy()

def icon_logo(name):
    t = name.upper(); w = t.split()
    if len(t) <= 12 or len(w) == 1: lines = [t]
    else:
        i = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))))
        lines = [' '.join(w[:i]), ' '.join(w[i:])]
    m = text_masks(lines, BEBAS); col = D[name][4]
    L = Layer()
    L.add(m.filter(ImageFilter.GaussianBlur(10)), '#000000', .7)
    for r, k in ((28, .9), (10, .7)): L.add(m.filter(ImageFilter.GaussianBlur(r)), col, k)
    L.add(m, '#ffffff'); return L.image()

def decade_logo(k):
    m = text_masks([k], OSWALD); L = Layer()
    sh = Image.new('L', (LW, LH), 0); sh.paste(m, (0, 6)); sh = sh.filter(ImageFilter.GaussianBlur(10))
    if k == '1970s':
        L.add(sh, '#000000', .85); L.add(m, vgrad('#fde047', '#f97316'))
    elif k == '1980s':
        for r in (24, 10, 4): L.add(m.filter(ImageFilter.GaussianBlur(r)), '#ff2bd6', 1.3)
        L.add(m, '#fff1fb')
    elif k == '1990s':
        for col, dx in (('#ff0040', -8), ('#00e5ff', 8)):
            o = Image.new('L', (LW, LH), 0); o.paste(m, (dx, 0)); L.add(o, col)
        L.add(m, '#f5f5f5')
    elif k == '2000s':
        L.add(sh, '#000000', .85); L.add(m.filter(ImageFilter.MaxFilter(9)), '#1e2950')
        yy = np.linspace(0, 1, LH)[:, None]; bb = m.getbbox(); t = np.clip((yy * LH - bb[1]) / (bb[3] - bb[1]), 0, 1)
        band = np.interp(t, [0, .36, .5, .52, .66, 1], [255, 210, 120, 70, 200, 240])
        L.add(m, np.repeat(np.repeat(band, LW, 1)[..., None], 3, 2) * np.array([.95, .97, 1.0], np.float32))
    elif k == '2010s':
        tube = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
        L.add(m.filter(ImageFilter.GaussianBlur(30)), '#ff3cb4', .9); L.add(tube.filter(ImageFilter.GaussianBlur(8)), '#ff50c8', 1.6)
        L.add(tube, '#ff78d7'); L.add(tube.filter(ImageFilter.MinFilter(3)), '#ffebfa')
    else:
        L.add(sh, '#000000', .6)
        bb = m.getbbox(); xx = np.linspace(0, 1, LW)[None, :, None]
        L.add(m, np.broadcast_to(np.array(rgb('#a7f3d0'), np.float32) * (1 - xx) + np.array(rgb('#e9d5ff'), np.float32) * xx, (LH, LW, 3)).copy())
    return L.image()


def build(folders, out, which=None):
    man = {}
    for coll, titles in folders:
        d = COLL[coll]
        for t in titles:
            if which and t not in which: continue
            s = slug(t); p = {k: f'{k}/{d}/{s}' for k in ('hero', 'logo')}
            for sub in (f'{d}-wide', f'hero/{d}', f'logo/{d}'): os.makedirs(f'{out}/{sub}', exist_ok=True)
            if coll == '🕰️ Decades':
                tile, hero, logo = wt.decade_tile(t), decade_hero(t), decade_logo(t)
            else:
                tile, hero, logo = icon_tile(t), (wt.hero_space().resize((HW, HH), Image.LANCZOS) if t == 'Space' else icon_hero(t)), icon_logo(t)
            tile.save(f'{out}/{d}-wide/{s}.jpg', quality=88); hero.save(f'{out}/hero/{d}/{s}.jpg', quality=85); logo.save(f'{out}/logo/{d}/{s}.png')
            man[f'{coll}||{t}'] = {'tile': f'{d}-wide/{s}.jpg', 'hero': f'hero/{d}/{s}.jpg', 'logo': f'logo/{d}/{s}.png'}
            print(coll, t)
    return man


if __name__ == '__main__':
    import json
    out = sys.argv[1]; src = sys.argv[2]
    data = json.load(open(src))
    folders = [(c['title'], [f['title'] for f in c['folders'] if c['title'] == '🕰️ Decades' or f['title'] in D]) for c in data if c['title'] in COLL]
    man = build(folders, out, set(sys.argv[3].split('|')) if len(sys.argv) > 3 else None)
    json.dump(man, open(f'{out}/wide.json', 'w'), ensure_ascii=False, indent=1)
