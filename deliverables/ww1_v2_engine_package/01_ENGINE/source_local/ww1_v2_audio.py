"""score + SFX for WWI intro v2. SFX deliberately sit UNDER the voice (user rule)."""
import numpy as np, subprocess, json, sys
sys.path.insert(0, "/home/user/engine")
import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100; DUR = 51.0; OFF = 0.5
def V(x): return x + OFF
n = int(DUR*SR); t = np.arange(n)/SR
rng = np.random.default_rng(1)
def env(start, a, d, length=None):
    e = np.zeros(n, np.float32); i0 = int(start*SR); L = int((length or (a + d))*SR)
    k = np.arange(L)/SR; seg = np.where(k < a, k/max(a, 1e-4), np.exp(-(k - a)/max(d, 1e-4)))
    i1 = min(n, i0 + L); e[i0:i1] = seg[:i1 - i0]; return e
def lp(x, a):  # one-pole lowpass
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x).astype(np.float32)
def hp(x, a): return (x - lp(x, a)).astype(np.float32)

mus = np.zeros(n, np.float32); sfx = np.zeros(n, np.float32)
# --- drone bed: D minor, swells with the story
sw = np.interp(t, [0, 4, 9.9, 18, 20, 30, 35.5, 38.8, 43.8, 48.5, 50, 51], [.5, .6, .7, .65, .8, .9, .6, .75, .85, 1.0, .8, 0])
for f, a in [(36.71, .30), (73.42, .22), (110.0, .12), (146.83, .07), (174.61, .05)]:
    mus += a*np.sin(2*np.pi*f*t + 0.3*np.sin(2*np.pi*0.11*t))*sw
air = lp(rng.normal(0, 1, n).astype(np.float32), 0.97)*0.25*sw
mus += air
# --- pulse ostinato (low string-ish saw, 8ths at 96 bpm) from map section on
bpm = 96; step = 60/bpm/2
saw = lambda f: 2*((t*f) % 1) - 1
notes = [73.42, 73.42, 87.31, 73.42, 65.41, 73.42, 87.31, 98.0]
ost = np.zeros(n, np.float32)
k = 0; tt = 9.9
while tt < 49.0:
    if not (35.4 < tt < 38.0):
        f = notes[k % 8]; i0 = int(tt*SR); L = int(step*SR*0.9)
        seg = (saw(f)[i0:i0 + L] + 0.5*saw(f*2.003)[i0:i0 + L]) * np.exp(-np.arange(L)/SR*6)
        ost[i0:i0 + L] += seg[:max(0, min(L, n - i0))]
    k += 1; tt += step
ost = lp(ost, 0.86)*0.22*np.interp(t, [9.9, 18, 20, 30, 43.8, 48, 49], [.5, .5, .8, 1, .9, 1.1, 0])
mus += ost
# --- low heartbeat thumps in the 37-days section
def thump(at, g=1.0, f0=70, f1=38, d=0.35):
    i0 = int(at*SR); L = int(d*SR); k = np.arange(L)/SR
    f = f1 + (f0 - f1)*np.exp(-k*12); ph = 2*np.pi*np.cumsum(f)/SR
    seg = np.sin(ph)*np.exp(-k*9)*g; i1 = min(n, i0 + L); return i0, seg[:i1 - i0]
def add(buf, at, seg_fn):
    i0, seg = seg_fn; buf[i0:i0 + len(seg)] += seg
for b in np.arange(30.3, 35.3, 0.62): add(mus, b, thump(b, .5)); add(mus, b + .18, thump(b + .18, .3))
# --- SFX (kept low)
def boom(at, g=1.0):
    i0, s1 = thump(at, g, 90, 32, 1.2)
    L = len(s1); nz = lp(rng.normal(0, 1, L).astype(np.float32), 0.9)*np.exp(-np.arange(L)/SR*5)*0.5*g
    return i0, s1 + nz
def whoosh(at, d=0.45, g=0.5):
    i0 = int((at - d*0.7)*SR); L = int(d*SR); k = np.arange(L)/L
    nz = rng.normal(0, 1, L).astype(np.float32); nz = hp(lp(nz, 0.6 + 0.35*0), 0.995)
    return i0, nz*np.sin(np.pi*k)**2*g
def tick(at, g=0.25, f=2600):
    i0 = int(at*SR); L = int(0.03*SR); k = np.arange(L)/SR
    return i0, np.sin(2*np.pi*f*k)*np.exp(-k*180)*g
def crack(at, g=0.9):
    i0 = int(at*SR); L = int(0.5*SR); k = np.arange(L)/SR
    nz = rng.normal(0, 1, L).astype(np.float32)
    return i0, (nz*np.exp(-k*40) + 0.6*np.sin(2*np.pi*60*k)*np.exp(-k*8))*g
def clank(at, g=0.5):
    i0 = int(at*SR); L = int(0.9*SR); k = np.arange(L)/SR
    s = sum(np.sin(2*np.pi*f*k)*np.exp(-k*dd) for f, dd in [(523, 6), (1187, 9), (1795, 12), (2633, 16), (3410, 20)])
    return i0, s*g*0.4 + rng.normal(0, 1, L)*np.exp(-k*60)*g*0.5
def stamp_sfx(at, g=0.6):
    i0, a = thump(at, g, 120, 60, 0.25); L = len(a)
    return i0, a + lp(rng.normal(0, 1, L).astype(np.float32), 0.5)*np.exp(-np.arange(L)/SR*30)*g*0.6
T_TICKS = [V(0.45) + 2.85*(k/8)**0.85 for k in range(9)]
for tk in T_TICKS: add(sfx, tk, tick(tk, 0.22, 1800))
for tk in np.linspace(V(14.14), V(15.1), 30): add(sfx, tk, tick(tk, 0.12, 3200))
for tk in np.linspace(V(29.86), V(30.55), 18): add(sfx, tk, tick(tk, 0.10, 2400))
for at, g in [(V(4.32), .6), (V(10.55), .75), (V(26.2), .55), (V(37.4), .6), (V(48.0), 1.0)]: add(sfx, at, boom(at, g))
for at in [V(4.32), V(10.6), V(17.62), V(22.22), V(22.98), V(26.2), V(28.62)]: add(sfx, at, stamp_sfx(at, .45))
for at in [V(38.42), V(39.36), V(40.74), V(41.5)]: add(sfx, at + .12, stamp_sfx(at + .12, .4))
add(sfx, V(17.6), crack(V(17.6), .7)); add(sfx, V(37.12), clank(V(37.12), .55))
for at in [4.55, 9.9, 12.1, 15.9, 18.6, 21.3, 23.4, 24.7, 28.0, 31.0, 35.5, 38.8, 43.8]: add(sfx, at, whoosh(at, .5, .35))
for at in [V(9.94), V(21.32), V(22.98), V(25.04), V(27.76)]: add(sfx, at + .3, whoosh(at + .3, .7, .25))   # arrow flights
add(sfx, 12.42, thump(12.42, .35))  # calendar lands
# --- voice
subprocess.check_call([FF, "-y", "-loglevel", "error", "-i", "/home/user/build/ww1/src/ww1_intro/voice_take_v1.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "/home/user/build/ww1v2/vo.raw"])
vo = np.fromfile("/home/user/build/ww1v2/vo.raw", np.float32)
voice = np.zeros(n, np.float32); i0 = int(OFF*SR); voice[i0:i0 + len(vo)] = vo[:n - i0]
# sidechain duck from VO envelope
e = lp(np.abs(voice), 0.9995); e = e/(e.max() + 1e-9)
duck = 1 - 0.55*np.clip(e*2.2, 0, 1)
def rms_db(x): return 20*np.log10(np.sqrt(np.mean(x[x != 0]**2)) + 1e-9)
vo_db = rms_db(voice)
mus *= 10**((vo_db - 17 - rms_db(mus))/20); mus *= duck          # bed ~17 dB under voice
sfx *= 10**((vo_db - 12 - rms_db(sfx))/20); sfx *= (1 - 0.35*np.clip(e*2.2, 0, 1))   # SFX under voice
fade = np.clip((DUR - t)/0.7, 0, 1); fin = np.clip(t/0.3, 0, 1)
mix = (voice + mus + sfx)*fade*fin
st = np.stack([mix + 0.0*mus, mix], 1).astype(np.float32)
st.tofile("/home/user/build/ww1v2/mix.raw")
subprocess.check_call([FF, "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "/home/user/build/ww1v2/mix.raw",
    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", str(SR), "/home/user/build/ww1v2/mix_v2.wav"])
out = subprocess.run([FF, "-hide_banner", "-i", "/home/user/build/ww1v2/mix_v2.wav", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
print("\n".join(out.strip().splitlines()[-12:]))
