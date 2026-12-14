# Python port of tools/film/film.html (same camera, cutout, caption and watermark math),
# used because no headless browser can be installed in this sandbox.
import json, math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, GY, FPS = 1080, 1920, 1790, 24
EP = sys.argv[1]
WEB = os.path.join(EP, 'web')
T = json.load(open(os.path.join(EP, 'build/timing.json')))
PLAN = json.load(open(os.path.join(EP, 'plan.json')))
FONT = '/home/claude/ep/font700.ttf'
fcap = ImageFont.truetype(FONT, 38, layout_engine=ImageFont.Layout.RAQM)
LAT = '/home/claude/ep/fontlatin700.ttf'
fcapL = ImageFont.truetype(LAT, 38, layout_engine=ImageFont.Layout.RAQM)
fwm = ImageFont.truetype(LAT, 26, layout_engine=ImageFont.Layout.RAQM)
from fontTools.ttLib import TTFont as _TT
_CM = set(_TT(FONT).getBestCmap().keys())
def runs(txt):
    out = []
    for ch in txt:
        lat = ord(ch) not in _CM
        if ch == ' ' and out: lat = out[-1][0]
        if out and out[-1][0] == lat: out[-1][1] += ch
        else: out.append([lat, ch])
    return out
def mixed(dr, x, yb, txt, **kw):
    rs = runs(txt); ws = [dr.textlength(t, font=fcapL if l else fcap) for l, t in rs]
    cx = x - sum(ws) / 2
    for (l, t), w in zip(rs, ws):
        dr.text((cx, yb), t, font=fcapL if l else fcap, anchor='ls', **kw); cx += w

clamp = lambda v, a, b: max(a, min(b, v))
def io(u):
    u = clamp(u, 0, 1); return u * u * (3 - 2 * u)
lerp = lambda a, b, u: a + (b - a) * u

BEATS = {b['id']: b for b in T['beats']}
def cue_t(ref, which='start'):
    bid, ci = ref
    return BEATS[bid]['cues'][ci][which]

PLATES = {}
def plate(n):
    if n not in PLATES: PLATES[n] = Image.open(os.path.join(WEB, 'set_' + n + '.jpg')).convert('RGB')
    return PLATES[n]
CUTS = {}
def cut(k):
    if k not in CUTS:
        im = Image.open(os.path.join(WEB, 'cut_' + k + '.png')).convert('RGBA')
        CUTS[k] = (im.convert('RGBa'), im.width, im.height)
    return CUTS[k]

# vignette (SVG radialGradient cx50% cy45% r75% on the 1080x1920 box)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((xx - 540) / (0.75 * W)) ** 2 + ((yy - 0.45 * H) / (0.75 * H)) ** 2)
va = np.clip((d - 0.6) / 0.4, 0, 1) * 0.38
VIG = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), (np.clip(va, 0, 1) * 255).astype(np.uint8)]), 'RGBA')

# scenes with absolute start times
SC = []
for s in PLAN['scenes']:
    s = dict(s); s['t0'] = 0.0 if s['at'] == 'start' else cue_t(s['at'])
    SC.append(s)
for i, s in enumerate(SC):
    s['t1'] = SC[i + 1]['t0'] if i + 1 < len(SC) else T['dur'] + 1
    s['tend'] = s['t1'] if i + 1 < len(SC) else T['dur']

def resolve(v):
    if isinstance(v, list): return cue_t(v[:2], v[2] if len(v) > 2 else 'start') + (v[3] if len(v) > 3 else 0)
    return v

def camera(s, t):
    u = clamp((t - s['t0']) / max(0.1, s['tend'] - s['t0']), 0, 1)
    z0, z1, cx0, cx1 = s['cam']
    z = lerp(z0, z1, io(u)); cx = lerp(cx0, cx1, u)
    cy = GY - 905 / z  # keeps feet ~75 px above the bottom edge at any zoom
    return z, cx, cy

def w2s(p, cam):
    z, cx, cy, sx, sy = cam
    return ((p[0] - cx) * z + 540 + sx, (p[1] - cy) * z + 960 + sy)

def draw_plate(img, s, cam):
    z, cx, cy, sx, sy = cam
    a = 1 / z; c = -(540 + sx) / z + cx + s['ox']; f = -(960 + sy) / z + cy
    p = plate(s['set']).transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BILINEAR)
    img.paste(p)

SHADOW = None
def shadow_sprite():
    global SHADOW
    if SHADOW is None:
        im = Image.new('L', (400, 120), 0); ImageDraw.Draw(im).ellipse((40, 40, 360, 80), fill=255)
        im = im.filter(ImageFilter.GaussianBlur(12))
        SHADOW = Image.merge('RGBA', [Image.new('L', im.size, 0)] * 3 + [im.point(lambda v: int(v * 0.38))])
    return SHADOW

def draw_char(img, c, x, y, rot, sxs, sys_, op, cam):
    src, sw, sh = cut(c['k']); h = c['h']; w = sw * h / sh
    z, cx, cy, sx, sy = cam
    # shadow
    sp = shadow_sprite(); swid = int(w * 0.75 * z); shg = int(60 * z)
    if swid > 4:
        s2 = sp.resize((swid, shg)); fx, fy = w2s((x, GY), cam)
        if op < 1: s2.putalpha(s2.getchannel('A').point(lambda v: int(v * op)))
        img.alpha_composite(s2, (int(fx - swid / 2), int(fy - shg / 2)))
    r = math.radians(rot); M = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]]) @ np.diag([sxs, sys_])
    corners = [(-w / 2, -h), (w / 2, -h), (-w / 2, 0), (w / 2, 0)]
    pts = [w2s((x + (M @ np.array(q))[0], y + (M @ np.array(q))[1]), cam) for q in corners]
    bx0 = max(0, int(min(p[0] for p in pts)) - 2); by0 = max(0, int(min(p[1] for p in pts)) - 2)
    bx1 = min(W, int(max(p[0] for p in pts)) + 3); by1 = min(H, int(max(p[1] for p in pts)) + 3)
    if bx1 <= bx0 or by1 <= by0: return
    Mi = np.linalg.inv(M); s0 = sh / h; O = np.array([540 + sx, 960 + sy])
    A = s0 * Mi / z
    b = s0 * (Mi @ ((np.array([bx0, by0]) - O) / z + np.array([cx, cy]) - np.array([x, y]))) + s0 * np.array([w / 2, h])
    layer = src.transform((bx1 - bx0, by1 - by0), Image.AFFINE, (A[0, 0], A[0, 1], b[0], A[1, 0], A[1, 1], b[1]), resample=Image.BICUBIC).convert('RGBA')
    if op < 1: layer.putalpha(layer.getchannel('A').point(lambda v: int(v * op)))
    img.alpha_composite(layer, (bx0, by0))

def fire_layer(img, fxw, t, cam, scale=1.0, alpha=1.0, pit=True, front=False):
    z = cam[0]; bx, by = w2s((fxw, GY - 40), cam)
    R = 4; rw, rh = int(900 * z * scale / R) + 2, int(1100 * z * scale / R) + 2
    L = Image.new('RGBA', (rw, rh), (0, 0, 0, 0)); dr = ImageDraw.Draw(L)
    ox, oy = rw / 2, rh - 60 * z / R
    k = z * scale / R
    if not front:
        dr.ellipse((ox - 380 * k, oy - 520 * k, ox + 380 * k, oy + 120 * k), fill=(255, 170, 70, int(70 * alpha)))
    cols = [(255, 120, 30, 170), (255, 175, 50, 200), (255, 225, 120, 215), (255, 248, 210, 230)]
    for li, col in enumerate(cols):
        sc = 1 - li * 0.22
        for j in range(7):
            ph = j * 1.7 + li
            hh = (480 + 160 * math.sin(t * 7.3 + ph) + 90 * math.sin(t * 11.1 + ph * 2)) * sc * k
            bw = (150 - abs(j - 3) * 18) * sc * k
            px = ox + (j - 3) * 60 * sc * k
            if abs(j - 3) > 2: hh *= 0.6
            tipx = px + 40 * k * math.sin(t * 5 + ph)
            poly = [(px - bw / 2, oy), (px - bw * 0.35, oy - hh * 0.45), (tipx, oy - hh), (px + bw * 0.35, oy - hh * 0.45), (px + bw / 2, oy)]
            dr.polygon(poly, fill=(col[0], col[1], col[2], int(col[3] * alpha)))
    L = L.filter(ImageFilter.GaussianBlur(2.2))
    L = L.resize((rw * R, rh * R), Image.BILINEAR)
    img.alpha_composite(L, (int(bx - rw * R / 2), int(by - (rh * R - 60 * z))))
    if pit:
        P = Image.new('RGBA', (int(420 * z * scale), int(110 * z * scale)), (0, 0, 0, 0)); pd = ImageDraw.Draw(P)
        pw, ph_ = P.size
        pd.polygon([(0, ph_ * 0.25), (pw, ph_ * 0.25), (pw * 0.9, ph_), (pw * 0.1, ph_)], fill=(92, 58, 34, int(255 * alpha)))
        pd.rectangle((0, 0, pw, ph_ * 0.28), fill=(186, 140, 64, int(255 * alpha)))
        pd.line((0, ph_ * 0.28, pw, ph_ * 0.28), fill=(60, 36, 20, int(255 * alpha)), width=max(1, int(3 * z)))
        img.alpha_composite(P, (int(bx - pw / 2), int(by - ph_ * 0.1)))

def embers(img, fxw, t, cam, n=22, op=0.9):
    dr = ImageDraw.Draw(img)
    for k in range(n):
        p = (t * 0.35 + k / n) % 1
        wx = fxw + math.sin(k * 2.3 + t * 0.8) * 220 * (0.3 + p)
        wy = GY - 200 - p * 1100
        sx_, sy_ = w2s((wx, wy), cam); r = 2.5 + (k % 3) * 1.6
        a = int(255 * op * math.sin(p * math.pi))
        dr.ellipse((sx_ - r, sy_ - r, sx_ + r, sy_ + r), fill=(255, 214, 120, a))

def rays(img, t, op=1.0):
    R = 4; L = Image.new('RGBA', (W // R, H // R), (0, 0, 0, 0)); dr = ImageDraw.Draw(L)
    cx2, cy2 = 540 / R, 700 / R
    for k in range(9):
        ang = -math.pi / 2 + (k - 4) * 0.17 + math.sin(t * 0.4) * 0.04
        pts = [(cx2, cy2), (cx2 + math.cos(ang - 0.045) * 700, cy2 + math.sin(ang - 0.045) * 700), (cx2 + math.cos(ang + 0.045) * 700, cy2 + math.sin(ang + 0.045) * 700)]
        dr.polygon(pts, fill=(255, 211, 106, int(255 * 0.16 * op)))
    L = L.filter(ImageFilter.GaussianBlur(2.5)).resize((W, H), Image.BILINEAR)
    img.alpha_composite(L)

def sparks(img, wx, t, cam, op=0.8):
    dr = ImageDraw.Draw(img)
    for k in range(26):
        a = k * 2.399 + t * 0.3; p = (t * 0.18 + k / 26) % 1; r = 420 * (0.25 + 0.75 * ((k * 0.37) % 1))
        px, py = w2s((wx + math.cos(a) * r, 1100 + math.sin(a) * r * 0.8 - p * 140), cam)
        rr = 2.5 + (k % 3) * 1.8; al = int(255 * op * math.sin(p * math.pi))
        dr.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(255, 224, 138, al))

def render_scene(s, t):
    z, cx, cy = camera(s, t); sx = sy = 0
    sh = s.get('shake')
    if sh is not None:
        d_ = t - resolve(sh)
        if 0 < d_ < 0.5: sx = math.sin(d_ * 60) * 9 * (1 - d_ / 0.5); sy = math.cos(d_ * 50) * 6 * (1 - d_ / 0.5)
    cam = (z, cx, cy, sx, sy)
    img = Image.new('RGBA', (W, H)); draw_plate(img, s, cam)
    fire = s.get('fire')
    if fire: fire_layer(img, fire['x'], t, cam, scale=fire.get('scale', 1.0), alpha=fire.get('alpha', 1.0))
    if 'rays' in s.get('fx', []): rays(img, t)
    fronts = []
    lt = t - s['t0']
    for c in s['ch']:
        x, y, op = c['x'], GY, 1.0
        if 'enter' in c:
            et = resolve(c.get('enter_at', s['t0'])); le = t - et; p = io(le / 0.9)
            x = c['x'] + c['enter'] * (1 - p)
            if 0 <= p < 1 and le > 0: y -= abs(math.sin(le * 9)) * 12 * (1 - p * 0.4)
            if le < 0: op = 0
        if 'rise' in c:
            rt = resolve(c['rise']); p0 = c.get('rise_p0', 0.0); dur = c.get('rise_dur', 1.3)
            p = p0 + (1 - p0) * io((t - rt) / dur) if t >= rt else (p0 if p0 > 0 else -1)
            if p < 0: op = 0; p = 0
            y = GY + c['h'] * 0.8 * (1 - p)
            fronts.append((c, p))
        if 'appear' in c: op *= io((t - resolve(c['appear'])) / 0.6)
        if 'gone' in c: op *= 1 - io((t - resolve(c['gone'])) / 0.7)
        if op <= 0.003: continue
        wv = c['h'] * 0.6
        breath = math.sin(t * 2.1 + wv); sway = 0.5 * math.sin(t * 0.9 + wv * 0.01)
        nd = 0
        for ref in c.get('spk', []):
            q = BEATS[ref[0]]['cues'][ref[1]]
            if q['start'] < t < q['end']: nd += math.sin((t - q['start']) * 9) * 1.1
        fl = -1 if c.get('flip') else 1
        draw_char(img, c, x, y, sway + nd, fl * (1 - 0.004 * breath), 1 + 0.011 * breath, op, cam)
    for c, p in fronts:
        if fire and p < 1:
            fire_layer(img, fire['x'], t + 0.37, cam, scale=fire.get('scale', 1.0) * 0.9, alpha=1 - io((p - 0.6) / 0.4), pit=True, front=True)
    if fire: embers(img, fire['x'], t, cam)
    if 'spark' in s.get('fx', []): sparks(img, s['ch'][0]['x'], t, cam)
    for fl_ in s.get('flash', []):
        d_ = t - resolve(fl_)
        if 0 <= d_ < 0.6:
            a = int(255 * 0.45 * (1 - d_ / 0.6))
            img.alpha_composite(Image.new('RGBA', (W, H), (255, 236, 180, a)))
    return img

def wrap(s):
    s = s.strip()
    if len(s) <= 24: return [s, '']
    words = s.split(' '); best, bd, pos, mid = 0, 1e9, 0, len(s) / 2
    for i, w in enumerate(words):
        pos += len(w) + 1; dd = abs(pos - mid)
        if i < len(words) - 1 and dd < bd: bd, best = dd, i + 1
    return [' '.join(words[:best]), ' '.join(words[best:])]

def overlay(img, t):
    tt = t
    img.alpha_composite(VIG)
    line = None
    if os.environ.get('NOCAP'): t = -99
    for b in T['beats']:
        for q in b['cues']:
            if q['start'] - 0.05 <= t <= q['end'] + 0.25: line = q
    if line:
        fa = clamp((t - (line['start'] - 0.05)) / 0.12, 0, 1); fb = clamp((line['end'] + 0.25 - t) / 0.12, 0, 1); a = min(fa, fb)
        L = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); dr = ImageDraw.Draw(L)
        for txt, yb in zip(wrap(line['text']), (150, 200)):
            if txt: mixed(dr, 540, yb, txt, fill=(255, 248, 232, 255), stroke_width=4, stroke_fill=(26, 18, 8, 255))
        if a < 1: L.putalpha(L.getchannel('A').point(lambda v: int(v * a)))
        img.alpha_composite(L, (0, 0))
    WM = Image.new('RGBA', (W, 130), (0, 0, 0, 0)); dr = ImageDraw.Draw(WM)
    dr.text((1030, 92), '@untoldstories-of-mahabharat', font=fwm, anchor='rs', fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    WM.putalpha(WM.getchannel('A').point(lambda v: int(v * 0.5)))
    img.alpha_composite(WM, (0, 0))

def frame(t):
    out = None
    for i, s in enumerate(SC):
        if not (s['t0'] - 0.3 <= t < s['t1']): continue
        im = render_scene(s, t)
        op = 1 if i == 0 else io((t - (s['t0'] - 0.3)) / 0.3)
        if out is None: out = im
        else:
            if op < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * op)))
            out.alpha_composite(im)
    if out is None: out = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    overlay(out, t)
    return out.convert('RGB')

if __name__ == '__main__':
    mode = sys.argv[2]
    if mode == 'stills':
        od = sys.argv[3]; os.makedirs(od, exist_ok=True)
        for ts in sys.argv[4].split(','):
            frame(float(ts)).save(os.path.join(od, 's_%06.2f.jpg' % float(ts)), quality=88)
    elif mode == 'frames':
        od, a, b = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); os.makedirs(od, exist_ok=True)
        for f in range(a, b):
            frame(f / FPS).save(os.path.join(od, 'f%05d.jpg' % f), quality=92)
    elif mode == 'cover':
        frame(float(sys.argv[4])).save(sys.argv[3], quality=90)
