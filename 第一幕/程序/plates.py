"""Act 1 plates: one aligned, graded 1920x1080 picture per output frame and layer.
usage: python3 plates.py 0-383   (or 144-167,216)   ->  work/pl/a, work/pl/b"""
import cv2, numpy as np, glob, os, sys, math
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
W, H = 1920, 1080
F32 = np.float32
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
lin = lambda f, a, b: clamp((f - a) / (b - a))
mix = lambda a, b, t: a + (b - a) * t
def io(x): x = clamp(x); return x * x * (3 - 2 * x)

_c = {}
def rd(p):
    if p not in _c:
        if len(_c) > 40: _c.clear()
        im = cv2.imread(p, cv2.IMREAD_COLOR)
        if im is None: raise FileNotFoundError(p)
        _c[p] = im.astype(F32) / 255.
    return _c[p]

def put(im, sx, sy, tx, ty, s, border='reflect', rot=0.):
    """source point (sx,sy) lands on canvas point (tx,ty) at scale s"""
    c, n = math.cos(rot) * s, math.sin(rot) * s
    M = np.array([[c, -n, tx - c * sx + n * sy], [n, c, ty - n * sx - c * sy]], F32)
    b = {'reflect': cv2.BORDER_REFLECT_101, 'black': cv2.BORDER_CONSTANT, 'edge': cv2.BORDER_REPLICATE}[border]
    if s < .75:
        k = .5 / s - .35
        im = cv2.GaussianBlur(im, (0, 0), k)
    return np.clip(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=b), 0, 1)

def flow(a, b):
    g = lambda x: cv2.cvtColor((np.clip(cv2.resize(x, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY)
    d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    f = d.calc(g(a), g(b), None)
    f = cv2.GaussianBlur(f, (0, 0), 2)
    return cv2.resize(f, (a.shape[1], a.shape[0])) * 2.
def between(a, b, t):
    if t < .02: return a
    if t > .98: return b
    fa, fb = flow(a, b), flow(b, a); h, w = a.shape[:2]
    X, Y = np.meshgrid(np.arange(w, dtype=F32), np.arange(h, dtype=F32))
    A = cv2.remap(a, X - fa[..., 0] * t, Y - fa[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    B = cv2.remap(b, X - fb[..., 0] * (1 - t), Y - fb[..., 1] * (1 - t), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return A * (1 - t) + B * t

# ------------------------------------------------------------------ look
LUM = np.array([.0722, .7152, .2126], F32)           # BGR
def luma(x): return (x @ LUM)[..., None]
def levels(x, lo, hi, g=1.): return np.clip((x - lo) / (hi - lo), 0, 1) ** (1. / g)
def scurve(x, k): return x * (1 - k) + (x * x * (3 - 2 * x)) * k
def sat(x, s): l = luma(x); return np.clip(l + (x - l) * s, 0, 1)
def tone(x, sh, hi):                                  # split toning, BGR multipliers
    l = luma(x); k = np.clip(l * 1.6, 0, 1); return np.clip(x * (np.array(sh, F32) * (1 - k) + np.array(hi, F32) * k), 0, 1)
def halation(x, amt=.35, th=.72, r=16):
    l = x * x; m = np.clip((l - th * th) / (1 - th * th), 0, 1); s = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    a = cv2.GaussianBlur(s, (0, 0), r / 4); b = cv2.GaussianBlur(s, (0, 0), r)
    g = cv2.resize(a * .6 + b * .6, (W, H), interpolation=cv2.INTER_LINEAR); wm = g.max(2, keepdims=True)
    return np.clip(np.sqrt(np.clip(l + g * amt + wm * amt * np.array([.10, .28, .75], F32), 0, 4)), 0, 1)
def grain(x, f, amt=.035, size=.75, seed=0):
    r = np.random.default_rng(f * 7919 + seed); n = r.standard_normal((H, W, 1)).astype(F32) * .8 + r.standard_normal((H, W, 3)).astype(F32) * .35
    n = cv2.GaussianBlur(n, (0, 0), size); n /= n.std() + 1e-6; l = luma(x); k = .35 + 1.3 * np.sqrt(np.clip(l, 0, 1)) * (1 - .55 * l)
    return np.clip(x + n * amt * k, 0, 1)
def dust(x, f, n=2, seed=3):
    r = np.random.default_rng(f * 104729 + seed); m = np.zeros((H, W), F32)
    for _ in range(r.integers(0, n + 1)):
        c = (int(r.integers(0, W)), int(r.integers(140, 940))); cv2.ellipse(m, c, (int(r.integers(1, 5)), int(r.integers(1, 3))), float(r.integers(0, 180)), 0, 360, float(r.choice([-.7, .55])), -1, cv2.LINE_AA)
    return np.clip(x + cv2.GaussianBlur(m, (0, 0), .8)[..., None], 0, 1)
def weave(f, a=.9): r = np.random.default_rng(f * 31 + 5); return (math.sin(f * 1.7) * .4 + r.standard_normal() * .45) * a, (math.sin(f * 2.3 + 1) * .4 + r.standard_normal() * .45) * a
def sharp(x, a, r=1.2): return np.clip(x + (x - cv2.GaussianBlur(x, (0, 0), r)) * a, 0, 1)

def t2(x, f, amt=1., gr=.034):
    """look shared by every generated 'film' picture: steel blue shadows, hard blacks, warm fire, halation, grain, dust"""
    y = tone(x, (1.34, 1.02, .74), (1.10, 1.01, .97)); x = x * (1 - amt) + y * amt
    x = levels(x, .035, .97, .96); x = scurve(x, .45); x = halation(x, .42, .62, 18); return dust(grain(x, f, gr), f)

# ------------------------------------------------------------------ sources
DVD = 'work/dvd/%s/%04d.jpg'; SR = 'work/sr/%s/%04d.jpg'
def dvd(c, i):
    p = SR % (c, i)
    if os.path.exists(p): return rd(p), 1440. / rd(p).shape[1]      # super-resolved 4:3 picture only
    x = rd(DVD % (c, i))[:, 240:1680]; y = cv2.bilateralFilter(x, 7, .05, 5); return sharp(y, .7, 2.0), 1.
def dvdput(im, k, cx, cy, s, f):                                     # cx,cy in 1440x1080 picture coordinates
    dx, dy = weave(f, .6); return put(im, cx / k, cy / k, 960 + dx, 540 + dy, s * k, 'reflect')

# --- 0:00 battle, 0:01 skull (slow motion that catches up), 0:02 crush, 0:03 three shots backwards
BAT = [69, 71, 73, 75, 77, 79, 81, 83, 85, 87, 89, 91, 93, 95, 97, 99, 101, 103, 105, 107, 109, 111, 113, 115, 117, 119]
SK = [4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32]
def grade_dvd(x, f, lo=.03, hi=.80, g=1.05, s=1.12): x = levels(x, lo, hi, g); x = sat(scurve(x, .30), s); return grain(halation(x, .22, .74, 16), f, .024)
def battle(f):
    if f < 12: x, k = dvd('a', BAT[6 + f]); return grade_dvd(dvdput(x, k, 720, 418, 1.40 + .04 * f / 12, f), f, .02, .74, 1.12)
    x, k = dvd('c', [36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 56][f - 12]); return grade_dvd(dvdput(x, k, 728, 392, 1.36 + .06 * (f - 12) / 12, f), f, .05, .72, 1.10)
def skull_at(u):
    i = int(u); a, k = dvd('c', SK[i]); t = u - i
    return (a if t < .03 else between(a, dvd('c', SK[i + 1])[0], t)), k
SKC = (735, 520)
def skull(f):
    if f < 48: x = (f - 24) / 24; u = min(2.97, 3 * x ** 1.55); im, k = skull_at(u); s = mix(1.36, 1.44, io(x))
    elif f < 60: u = [3, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13][f - 48]; im, k = dvd('c', SK[u]); s = 1.44 + .004 * (f - 48)
    else: u = [13, 12, 11, 10, 9, 8, 7, 6, 5, 4, 3, 1][f - 60]; im, k = dvd('c', SK[u]); s = 1.485 - .004 * (f - 60)
    y = dvdput(im, k, SKC[0], SKC[1], s, f)
    if 24 <= f < 48:                                                # shadow of the falling foot
        q = lin(f, 36, 47); Y = np.linspace(0, 1, H, dtype=F32)[:, None, None]; y = y * (1 - .55 * q * np.clip(1 - (Y - q * .9) * 4., 0, 1))
    return grade_dvd(y, f, .02, .66, 1.12, 1.05)
def back(f):
    k_ = (f - 72) // 8; j = (f - 72) % 8
    if k_ == 0: im, k = dvd('a', [23, 21, 19, 17, 15, 13, 11, 9][j]); return grade_dvd(dvdput(im, k, 726, 610, 1.40 + .012 * j, f), f, .03, .66, 1.15)
    if k_ == 1: im, k = dvd('c', [124, 120, 118, 114, 112, 108, 106, 102][j]); return grade_dvd(dvdput(im, k, 720, 660, 1.40 + .012 * j, f), f, .02, .80)
    x = rd('work/raw/hk/%03d.jpg' % [50, 48, 47, 45, 43, 41, 39, 36][j]); x = levels(x, .17, .95, .80); return grain(halation(scurve(put(x, 960, 470, 960, 540, 1.24 + .012 * j), .35), .18, .85, 14), f, .026)

# --- 0:06 San Francisco now / 2029
def sf_now(f):
    x = rd('../画面/旧金山_2026.jpg'); s = W / x.shape[1]; z = 1.02 + .035 * lin(f, 144, 192)
    y = put(x, .5 * x.shape[1], .374 * x.shape[0], 960, 470, s * z); y = levels(y, .015, .93, 1.02); return grain(halation(y, .30, .70, 14), f, .016)
def sf_29(f):
    i = 26 + (f - 168) if f < 176 else 78 + (f - 176); x = rd('work/seq/sf/%03d.jpg' % i); z = 1.02 + .035 * lin(f, 144, 192); dx, dy = weave(f)
    y = put(x, 960, .374 * 1080, 960 + dx, 470 + dy, z); y = sharp(y, .5, 1.6)
    l = luma(y); Y = np.linspace(0, 1, H, dtype=F32)[:, None, None]; y = y * (1 - .42 * np.clip(1 - Y * 2.6, 0, 1))                     # night, not dusk
    m = np.clip((y[..., 2:3] - y[..., 0:1]) * 4 - .1, 0, 1); y = y * (.80 + .75 * m)                                                      # fires up, rest down
    return t2(y, f, .85, .036)

# --- 0:08 machine hall now / 2029
VP = (.5035, .4770); VY = 575.
def tunnel(im, D, L=.32, vp=(960., VY)):
    h, w = im.shape[:2]; k = w / W; X, Y = np.meshgrid(np.arange(W, dtype=F32) - vp[0], np.arange(H, dtype=F32) - vp[1])
    rho = np.maximum(np.abs(X) / 960., np.maximum(Y / 497., -Y / 686.)); p = (D / L) % 1.; out = 0
    for d, wt in ((p * L, p), ((p + 1) * L, 1 - p)):
        q = 1. / (1. + d * rho); out = out + wt * cv2.remap(im, (X * q) * k + VP[0] * w, (Y * q) * k + VP[1] * h, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return out
def hall_now(f):
    im = rd('../画面/机房_2026.jpg'); x = (f - 192) / 24; D = lambda x: .55 * x + 4.6 * x ** 3; n = 10 if f > 200 else 5; y = 0
    for i in range(n): y = y + tunnel(im, D(x + (i / n) * .55 / 24)) / n
    y = levels(y, .01, .92, 1.05); return grain(halation(y, .30, .72, 16), f, .016)
def hall_29(f):
    i = 5 + (f - 216) if f < 224 else 25 + (f - 224); x = rd('work/seq/hall/%03d.jpg' % i); dx, dy = weave(f); y = sharp(put(x, VP[0] * W, VP[1] * H, 960 + dx, VY + dy, 1.), .55, 1.5)
    return t2(y, f, .75 if f < 224 else .35, .034)
def torso(f): x = rd('work/raw/torso/%03d.jpg' % (4 + f - 232)); dx, dy = weave(f, .4); return grain(halation(levels(put(x, 960, 330, 960 + dx, 540 + dy, 1.36), .01, .94), .25, .8, 14), f, .018)

# --- 0:11 machine view (film), text columns held from one frame
def hud(f):
    u = 5 + 8 * (f - 264) / 23.; i = min(12, int(u)); a, b = (rd('work/hud/%03d.jpg' % j) for j in (i, i + 1)); y = between(a, b, u - i).copy(); T = rd('work/hud/013.jpg')
    m = np.zeros((H, W, 1), F32); m[205:545, 0:372] = 1; m[618:775, 0:560] = 1; m = cv2.GaussianBlur(m, (0, 0), 7)[..., None]; y = y * (1 - m) + T * m
    return grain(np.clip(y, 0, 1), f, .020)

# --- 0:12 walk on / out of the fire
def stage(f):
    x = rd('work/seq/stage/%03d.jpg' % (40 + f - 288)); y = put(x, ST[0], ST[1], 960, 215, ST[2], 'reflect'); y = sharp(y, .4, 1.6)
    X = (np.arange(W, dtype=F32)[None, :, None] - 960) / 960; Y = (np.arange(H, dtype=F32)[:, None, None] - 540) / 540; y = y * (1 - .42 * np.clip(X * X * .8 + Y * Y * .7, 0, 1)); return grain(levels(y, .03, 1.02, .94), f, .016)
def fire(f):
    x = rd('work/raw/fire2/%03d.jpg' % (4 + f - 300)); y = put(x, FI[0], FI[1], 960, 215, FI[2], 'reflect'); return grain(levels(y, .025, .95, 1.02), f, .012)
ST = (888., 158., 1.0); FI = (1676., 659., 1.2)

# --- 0:13 face / skull, same head position and size
EY = 470.
_W = {}
def clean_wall():                                                    # the generated backdrop had a faint grey smudge left of the head
    if 'w' not in _W:
        x = rd('../画面/人像剪影.jpg').copy(); y0, y1, x0, x1 = 200, 312, 955, 1130; r = x[y0-30:y1+30, x0-30:x1+30].copy()
        wall = (r.mean(2, keepdims=True) > .74).astype(F32); wall = cv2.erode(wall[:, :, 0], np.ones((5, 5)))[:, :, None]
        g = lambda a, k: (lambda b: b[:, :, None] if b.ndim == 2 else b)(cv2.GaussianBlur(a, (0, 0), k)); low = g(r * wall, 7) / np.maximum(g(wall, 7), 1e-3); h = r.shape[0]
        top, bot = low[18:26].mean(0, keepdims=True), low[h-26:h-18].mean(0, keepdims=True); t = np.linspace(0, 1, h, dtype=F32)[:, None, None]; want = g((top * (1 - t) + bot * t).astype(F32), 9)
        yy = np.minimum(np.arange(h), h - 1 - np.arange(h)) / 26.; xx = np.minimum(np.arange(r.shape[1]) / 26., 1.); m = np.clip(yy, 0, 1)[:, None] * xx[None, :]
        x[y0-30:y1+30, x0-30:x1+30] = np.clip(r + (want - low) * (g(wall, 1.5) * m[:, :, None]), 0, 1); _W['w'] = x
    return _W['w']
def man(f):
    x = clean_wall(); s = 1.05 * mix(1., 1.045, lin(f, 312, 336)); y = put(x, 1351, 350, 960, EY, s, 'reflect')
    X = (np.arange(W, dtype=F32)[None, :, None] - 960) / 960; Y = (np.arange(H, dtype=F32)[:, None, None] - 540) / 540; y = y * (1 - .50 * np.clip(X * X * .9 + Y * Y * .5, 0, 1)); return grain(levels(y, .03, 1.0, .92), f, .016)
def skullface(f):
    n = 5 + f - 320 if f < 328 else (13 + f - 328 if f < 332 else 50 + f - 332); x = rd('work/raw/face/%03d.jpg' % n); q = np.arange(x.shape[1], dtype=F32); x = x * (np.clip((q - 246) / 150, 0, 1) * np.clip((1674 - q) / 150, 0, 1))[None, :, None] ** 1.3; s = .77 * mix(1., 1.03, lin(f, 320, 336)); return grain(levels(put(x, 962, 460, 960, EY, s, 'black'), .015, .93), f, .014)
def eye(f):
    n = [28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39][f - 336] if f < 348 else 40; x = rd('work/raw/face/%03d.jpg' % n); q = lin(f, 336, 347); z = lin(f, 347, 359)
    s = mix(1.50, 1.86, io(q)) * (22 / 1.86) ** (z ** 1.35); t = io(lin(f, 338, 353)); y = put(x, 1047, 553, mix(1114, 960, t), mix(EY, 540, t), s, 'reflect')
    y = halation(levels(y, .012, .93), .55, .45, 22); return grain(y, f, .014)

def layer(f):
    a = b = None
    if f < 24: a = battle(f)
    elif f < 72: a = skull(f)
    elif f < 96: a = back(f)
    elif f < 144: pass
    elif f < 168: a = sf_now(f)
    elif f < 182: a, b = sf_now(f), sf_29(f)
    elif f < 192: a = sf_29(f)
    elif f < 216: a = hall_now(f)
    elif f < 232: a = hall_29(f)
    elif f < 240: a = torso(f)
    elif f < 264: pass
    elif f < 280: b = hud(f)
    elif f < 288: a = hud(f)
    elif f < 300: a = stage(f)
    elif f < 312: a = fire(f)
    elif f < 320: a = man(f)
    elif f < 336: a = skullface(f); b = man(f) if f >= 324 else None
    elif f < 360: a = eye(f)
    return a, b
def job(f):
    for n, x in zip('ab', layer(f)):
        p = f'work/pl/{n}/{f:04d}.jpg'
        if x is None:
            if os.path.exists(p): os.remove(p)
            continue
        cv2.imwrite(p, (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    return f
if __name__ == '__main__':
    import time; t0 = time.time(); fr = []
    for s in sys.argv[1].split(','):
        p = s.split(':'); st = int(p[1]) if len(p) > 1 else 1; q = p[0].split('-'); fr += list(range(int(q[0]), int(q[-1]) + 1, st))
    [os.makedirs(f'work/pl/{n}', exist_ok=True) for n in 'ab']
    with ProcessPoolExecutor(4) as ex: n = len(list(ex.map(job, fr)))
    print(n, 'frames', round(time.time() - t0, 1), 's')
