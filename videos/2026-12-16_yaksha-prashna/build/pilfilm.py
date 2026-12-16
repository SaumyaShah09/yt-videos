# PIL port of tools/film/film.html (no browser available here).
# usage: pilfilm.py frames OUTDIR START END STEP   |  pilfilm.py stills OUTDIR t1,t2  |  pilfilm.py cover OUT.jpg T
import json, math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, GY, FPS = 1080, 1920, 1790, 24
BASE = '/home/claude/yaksha/'
T = json.load(open(BASE + 'build/timing.json'))
PLAN = json.load(open(BASE + 'plan.json'))
FONT = ImageFont.truetype(BASE + 'nd.ttf', 38, layout_engine=ImageFont.Layout.RAQM)
WMF = ImageFont.truetype(BASE + 'nd.ttf', 26, layout_engine=ImageFont.Layout.RAQM)
clamp = lambda v, a, b: max(a, min(b, v))
def io(u):
    u = clamp(u, 0, 1); return u * u * (3 - 2 * u)
lerp = lambda a, b, u: a + (b - a) * u
SETS, CUTS = {}, {}
def setimg(n):
    if n not in SETS: SETS[n] = Image.open(BASE + f'web/set_{n}.jpg').convert('RGB')
    return SETS[n]
def cut(n):
    if n not in CUTS: CUTS[n] = Image.open(BASE + f'web/cut_{n}.png').convert('RGBA')
    return CUTS[n]
# vignette
def make_vig():
    small = Image.new('L', (108, 192)); px = small.load()
    for y in range(192):
        for x in range(108):
            dx = (x / 108 - 0.5); dy = (y / 192 - 0.45) * 192 / 108
            r = math.hypot(dx, dy) / (0.75 * math.hypot(0.5, 0.5 * 192 / 108) * 1.0)
            a = 0 if r < 0.6 else min(1, (r - 0.6) / 0.4) * 0.38
            px[x, y] = int(a * 255)
    return small.resize((W, H), Image.BILINEAR)
VIG = make_vig()
BLACK = Image.new('RGB', (W, H), (0, 0, 0))
def shadow_sprite(rx, ry=20):
    pad = 30; im = Image.new('L', (int(2 * rx + 2 * pad), int(2 * ry + 2 * pad)))
    ImageDraw.Draw(im).ellipse([pad, pad, pad + 2 * rx, pad + 2 * ry], fill=int(0.38 * 255))
    return im.filter(ImageFilter.GaussianBlur(9)), pad
beats = T['beats']; DUR = T['dur']
def wrap(s):
    s = s.strip()
    if len(s) <= 24: return [s, '']
    words = s.split(' '); mid = len(s) / 2; pos = 0; best = 0; bd = 1e9
    for i, w in enumerate(words):
        pos += len(w) + 1; d = abs(pos - mid)
        if i < len(words) - 1 and d < bd: bd = d; best = i + 1
    return [' '.join(words[:best]), ' '.join(words[best:])]

def draw_scene(i, t):
    b = beats[i]; p = PLAN[b['id']]; t0 = b['start']
    u = clamp((t - t0) / max(0.1, b['end'] - t0), 0, 1)
    z0, z1, cx0, cx1, cy0, cy1 = p['cam']
    z = lerp(z0, z1, io(u)); cx = lerp(cx0, cx1, u); cy = lerp(cy0, cy1, u)
    sx = sy = 0
    if p['fx'] == 'shake':
        lc = b['cues'][-1]; d = t - lc['start']
        if 0 < d < 0.5: sx = math.sin(d * 60) * 9 * (1 - d / 0.5); sy = math.cos(d * 50) * 6 * (1 - d / 0.5)
    ox = p['ox']
    def ws(x, y):  # world -> screen
        return ((x - cx) * z + 540 + sx, (y - cy) * z + 960 + sy)
    a = 1 / z
    frame = setimg(p['set']).transform((W, H), Image.AFFINE,
        (a, 0, (-540 - sx) * a + cx + ox, 0, a, (-960 - sy) * a + cy), resample=Image.BILINEAR)
    frame = frame.convert('RGBA')
    lt = t - t0
    for c in p['ch']:
        img = cut(c['k']); h = c['h']; w = img.width * h / img.height
        x, y, o = c['x'], GY, 1.0
        if 'enter' in c:
            pp = io(lt / 0.9); x = c['x'] + c['enter'] * (1 - pp)
            if pp < 1: y -= abs(math.sin(lt * 9)) * 12 * (1 - pp * 0.4)
        breath = math.sin(t * 2.1 + w); sway = 0.5 * math.sin(t * 0.9 + w * 0.01)
        nd = 0
        for ci in c.get('spk', []):
            q = b['cues'][ci] if ci < len(b['cues']) else None
            if q and q['start'] < t < q['end']: nd += math.sin((t - q['start']) * 9) * 1.1
        if 'fall' in c:
            q = b['cues'][c['fall']]; d = t - (q['end'] - 0.2)
            if d > 0: pp = io(d / 0.9); o = 1 - pp; y += pp * 40
        if 'fadeIn' in c:
            q = b['cues'][c['fadeIn']]; o = io((t - (q['start'] - 0.1)) / 0.8)
        o = clamp(o, 0, 1)
        if o <= 0.01: continue
        sY = 1 + 0.011 * breath; sX = 1 - 0.004 * breath
        fx_, fy_ = ws(x, y)
        # shadow
        sh, pad = shadow_sprite(w * 0.30 * z)
        sh = sh.point(lambda v: int(v * o))
        shimg = Image.new('RGBA', sh.size, (0, 0, 0, 0)); shimg.putalpha(sh)
        frame.alpha_composite(shimg, (int(fx_ - sh.width / 2), int(fy_ - sh.height / 2)))
        cw = max(2, int(round(w * z * sX))); chh = max(2, int(round(h * z * sY)))
        ci_ = img.resize((cw, chh), Image.BILINEAR)
        if c.get('flip'): ci_ = ci_.transpose(Image.FLIP_LEFT_RIGHT)
        ang = sway + nd
        padx = int(chh * 0.04) + 4
        big = Image.new('RGBA', (cw + 2 * padx, chh + padx), (0, 0, 0, 0)); big.paste(ci_, (padx, 0))
        big = big.rotate(-ang, resample=Image.BILINEAR, center=(padx + cw / 2, chh))
        if o < 1:
            al = big.getchannel('A').point(lambda v: int(v * o)); big.putalpha(al)
        frame.alpha_composite(big, (int(round(fx_ - padx - cw / 2)), int(round(fy_ - chh))))
    # fx
    f = p['fx']
    if f == 'rays':
        lay = Image.new('L', (W, H)); d = ImageDraw.Draw(lay)
        X0, Y0 = ws(540, 900)
        for k in range(9):
            ang = -math.pi / 2 + (k - 4) * 0.17 + math.sin(t * 0.4) * 0.04; L = 1300 * z
            d.polygon([(X0, Y0), (X0 + math.cos(ang - 0.045) * L, Y0 + math.sin(ang - 0.045) * L),
                       (X0 + math.cos(ang + 0.045) * L, Y0 + math.sin(ang + 0.045) * L)], fill=int(0.13 * 0.9 * 255))
        lay = lay.resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(9 * z / 4)).resize((W, H), Image.BILINEAR)
        col = Image.new('RGBA', (W, H), (255, 211, 106, 255)); col.putalpha(lay); frame.alpha_composite(col)
    if f == 'spark':
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        ccx = p['ch'][0]['x']; n = 26; rad = 420
        for k in range(n):
            ang = k * 2.399 + t * 0.3; pp = (t * 0.18 + k / n) % 1; r = rad * (0.25 + 0.75 * ((k * 0.37) % 1))
            X, Y = ws(ccx + math.cos(ang) * r, 1100 + math.sin(ang) * r * 0.8 - pp * 140)
            rr = (2.5 + (k % 3) * 1.8) * z; al = int(255 * 0.8 * math.sin(pp * math.pi))
            d.ellipse([X - rr, Y - rr, X + rr, Y + rr], fill=(255, 224, 138, al))
        frame.alpha_composite(lay)
    return frame

def render(t, ui=True):
    out = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    for i, b in enumerate(beats):
        t0 = b['start']; t1 = beats[i + 1]['start'] if i < len(beats) - 1 else DUR + 1
        if not (t0 - 0.3 <= t < t1): continue
        op = 1 if i == 0 else io((t - (t0 - 0.3)) / 0.3)
        fr = draw_scene(i, t)
        out = fr if op >= 1 else Image.blend(out, fr, op)
    out = Image.composite(BLACK.convert('RGBA'), out, VIG)
    if ui:
        d = ImageDraw.Draw(out)
        line = None
        for b in beats:
            for q in b['cues']:
                if q['start'] - 0.05 <= t <= q['end'] + 0.25: line = q
        if line:
            fa = clamp((t - (line['start'] - 0.05)) / 0.12, 0, 1); fb = clamp((line['end'] + 0.25 - t) / 0.12, 0, 1); op = min(fa, fb)
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            for txt, yy in zip(wrap(line['text']), (150, 200)):
                if txt: dl.text((540, yy), txt, font=FONT, anchor='ms', fill=(255, 248, 232, 255), stroke_width=4, stroke_fill=(26, 18, 8, 255))
            if op < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * op)))
            out.alpha_composite(lay)
        wm = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(wm).text((1030, 92), '@untoldstories-of-mahabharat', font=WMF, anchor='rs', fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
        wm.putalpha(wm.getchannel('A').point(lambda v: int(v * 0.5))); out.alpha_composite(wm)
    return out.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'frames':
        out, a, bb, step = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
        for fno in range(a, bb, step): render(fno / FPS).save(f'{out}/f{fno:05d}.jpg', quality=90)
    elif mode == 'stills':
        for t in [float(x) for x in sys.argv[3].split(',')]: render(t).save(f'{sys.argv[2]}/s_{t:06.2f}.jpg', quality=85)
    elif mode == 'cover':
        render(float(sys.argv[3]), ui=False).save(sys.argv[2], quality=92)
