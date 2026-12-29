"""Assemble the film: python3 mix.py FRAMES_DIR CLOSEUP_DIR OUT.mp4 [--audio-only]"""
import sys, os, subprocess, tempfile, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FR, CL, OUT = sys.argv[1:4]; SR = 44100; FPS = 24
SHOTS = [('s1', 108), ('s2', 134), ('s3', 96), ('s4', 106), ('s5', 110), ('s6', 240), ('s7', 101), ('s8', 115), ('s9', 72)]
start = {}; t = 0
for s, n in SHOTS: start[s] = t/FPS; t += n
DUR = t/FPS
# voice line: (from, to) in voice.mp3, shot, delay inside the shot, subtitle pieces (text, start in voice.mp3)
LINES = [(0, 4.22, 's1', .30, [('This stump is not dead.', 0), ('It can feed you mangoes again.', 1.84)]),
 (4.40, 9.80, 's2', .15, [('Old mango trees grow too tall.', 4.48), ('The fruit is up there.', 7.04), ('You are down here.', 8.40)]),
 (9.84, 12.44, 's3', .20, [('So cut it back, and leave a low stump.', 9.92)]),
 (12.48, 16.76, 's4', .05, [('The roots are still alive.', 12.56), ('Soon, new shoots burst out.', 14.48)]),
 (16.80, 21.08, 's5', .10, [('Keep a few strong ones,', 16.88), ('spread around the stump.', 18.40), ('Remove the rest.', 19.84)]),
 (21.12, 30.10, 's6', .05, [('When they are as thick as a pencil,', 21.20), ('split one open.', 23.04), ('Shape a cutting from a variety you love', 24.40), ('into a wedge.', 26.64), ('Slide it in, and wrap it tight.', 27.92)]),
 (30.16, 34.06, 's7', .10, [('New leaves. New branches.', 30.24), ('Then, flowers.', 32.48)]),
 (34.08, 38.28, 's8', .20, [('In about two to three years:', 34.16), ('mangoes you can reach by hand.', 36.08)]),
 (38.32, 39.55, 's9', .45, [('Would you cut yours?', 38.40)])]
R = np.random.default_rng(3); N = int(DUR*SR); voice = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N); T = np.arange(N)/SR
raw = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{HERE}/voice.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
def put(buf, x, at, g=1):
    i = int(at*SR); x = x[:max(0, len(buf)-i)]; buf[i:i+len(x)] += x*g
srt = []
for a, b, s, d, subs in LINES:
    x = raw[int(a*SR):int(b*SR)].copy(); f = int(.02*SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); at = start[s]+d; put(voice, x, at)
    for i, (txt, w) in enumerate(subs): srt.append((at+w-a, at+(subs[i+1][1] if i+1 < len(subs) else b)-a-.04, txt))
# ---- effects ----
def band(d, lo, hi):
    n = int(d*SR); X = np.fft.rfft(R.normal(size=n)); f = np.fft.rfftfreq(n, 1/SR); X *= np.exp(-(np.clip(f-hi, 0, None)/(hi*.3))**2)*np.exp(-(np.clip(lo-f, 0, None)/(lo*.3+1))**2); x = np.fft.irfft(X, n); return x/np.abs(x).max()
def env(n, a, r): e = np.ones(n); i, j = int(a*SR), int(r*SR); e[:i] = np.linspace(0, 1, i); e[-j:] *= np.linspace(1, 0, j)**1.5; return e
def swish(d, lo, hi): x = band(d, lo, hi); return x*env(len(x), d*.35, d*.6)
def pop(f, d=.12): u = np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(f*u+f*.9*u*u*3))*np.exp(-u*34)
def bell(f, d=1.2): u = np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*u)+.35*np.sin(2*np.pi*f*2.01*u)*np.exp(-u*5))*np.exp(-u*4.2)
def thud(d=1.1): u = np.arange(int(d*SR))/SR; return np.sin(2*np.pi*(46*u+9*(1-np.exp(-u*9))))*np.exp(-u*5)+.5*band(d, 60, 700)*np.exp(-u*6)
amb = band(DUR, 250, 1600); amb *= .6+.4*np.sin(2*np.pi*.07*T+1); fx += amb*.018                     # breeze
for _ in range(17):                                                                                     # birds
    at = R.uniform(0, DUR-1); f = R.uniform(2300, 3900)
    for k in range(R.integers(2, 5)): u = np.arange(int(.085*SR))/SR; put(fx, np.sin(2*np.pi*(f*u+R.uniform(-900, 900)*u*u*5))*np.hanning(len(u)), at+k*.13, .012)
s = start['s1']
for i in range(8): put(fx, pop(420+45*i), s+.45+.13*i, .10)
put(fx, swish(1.5, 500, 5000), s+1.9, .10); [put(fx, bell(880*2**(k/12)), s+3.4+.09*i, .035) for i, k in enumerate((0, 4, 7, 12))]
s = start['s2']; [put(fx, band(.14, 120, 1500)*np.exp(-np.arange(int(.14*SR))/SR*26), s+x, .16) for x in (.84, 1.89)]; put(fx, swish(1.3, 300, 2500), s+1.9, .07); put(fx, swish(1.0, 300, 2500), s+4.0, .05)
s = start['s3']; tt = .0
while tt < 2.25: put(fx, band(.26, 900, 5200)*np.hanning(int(.26*SR)), s+tt, .13); tt += np.pi/9.5
put(fx, band(.5, 700, 5000)*np.exp(-np.arange(int(.5*SR))/SR*9), s+2.45, .22); put(fx, swish(1.5, 150, 2600), s+2.6, .22); put(fx, thud(), s+3.8, .60)
s = start['s4']
for i in range(8): put(fx, pop(360+38*i), s+.7+.36*i, .13); put(fx, swish(.35, 1800, 7000), s+.8+.36*i, .035)
s = start['s5']
for i in range(4): put(fx, band(.05, 1500, 8000)*np.exp(-np.arange(int(.05*SR))/SR*70), s+2.47+.16*i, .30); put(fx, swish(.35, 1200, 6000), s+2.60+.16*i, .06)
s = start['s6']; src = lambda f: s+float(np.interp(f, [1, 134, 153, 157, 189, 216], [1, 161, 180, 187, 219, 240]))/FPS         # closeup frame -> film time
put(fx, swish(.4, 2500, 9000), src(16), .20); put(fx, swish(.6, 900, 6000), src(28), .06); put(fx, band(.9, 500, 3800)*env(int(.9*SR), .1, .4), src(42), .13)
for f in (93, 120): put(fx, swish(.55, 1800, 8000), src(f), .17)
put(fx, swish(.5, 500, 2500), src(140), .07); put(fx, pop(190, .18), src(152), .30)
for i in range(7): put(fx, swish(.3, 1500, 7000), src(157+4.5*i), .07)
for i, f in enumerate((192, 197, 202)): put(fx, pop(520+90*i), src(f), .11)
s = start['s7']; put(fx, swish(1.6, 700, 6000), s+.7, .08); [put(fx, bell(1047*2**(k/12)), s+2.75+.10*i, .028) for i, k in enumerate((0, 2, 4, 7, 9))]
s = start['s8']; [put(fx, band(.16, 200, 2600)*np.exp(-np.arange(int(.16*SR))/SR*22), s+1.39*x, .12) for x in (.53, .78, 1)]; put(fx, pop(260, .15), s+2.80, .25); put(fx, swish(.35, 1500, 6000), s+2.80, .10); [put(fx, bell(784*2**(k/12)), s+4.1+.08*i, .03) for i, k in enumerate((0, 4, 7))]
# ---- music: soft plucked pattern, written here so there is nothing to license ----
def pluck(f, d=1.6): u = np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*f*k*u)*np.exp(-u*(2.6+1.5*k)) for k, a in ((1, 1), (2, .45), (3, .22), (4, .1)))
hz = lambda m: 440*2**((m-69)/12); beat = 60/96; CH = [(48, 64, 67, 72), (45, 64, 69, 72), (41, 65, 69, 72), (43, 62, 67, 71)]; i = 0
while i*beat/2 < DUR-1.8:
    c = CH[(i//8) % 4]; at = i*beat/2; k = i % 8
    if k in (0, 5): put(mus, pluck(hz(c[0]), 1.8), at, .30)
    if k in (0, 2, 3, 5, 6): put(mus, pluck(hz(c[1:][(0, 0, 1, 2, 0, 1, 2, 0)[k]])), at, .13+.02*(k == 0))
    i += 1
put(mus, sum(pluck(hz(m), 2.2) for m in (48, 64, 67, 72, 76))/2.2, DUR-1.75, .32); mus *= np.minimum(1, T/.5)*np.minimum(1, (DUR-T)/.7)
e = np.convolve(np.abs(voice), np.ones(4410)/4410, 'same'); duck = 1-.50*np.clip(e/.03, 0, 1); duck = np.convolve(duck, np.ones(8820)/8820, 'same')
voice *= .80/np.abs(voice).max(); mix = voice+fx*(.35+.65*duck)+mus*.34*duck; mix = np.tanh(mix*1.05)
tmp = tempfile.mkdtemp(); wv = f'{tmp}/a.wav'
with wave.open(wv, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1)*32000).astype('<i2').tobytes())
ts = lambda x: f'{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x*1000)%1000:03d}'
open(f'{HERE}/captions-en.srt', 'w').write('\n'.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n{x}\n' for i, (a, b, x) in enumerate(srt)))
AF = 'loudnorm=I=-15:TP=-1.5:LRA=9'
if '--audio-only' in sys.argv: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wv, '-af', AF, OUT], check=True); print(DUR, start); sys.exit()
with open(f'{tmp}/l.txt', 'w') as f:
    for s, n in SHOTS:
        for i in range(1, n+1):
            p = f'{CL}/{i:04d}.jpg' if s == 's6' else f'{FR}/{s}_{i:04d}.jpg'; assert os.path.exists(p), p; f.write(f"file '{os.path.abspath(p)}'\nduration {1/FPS:.8f}\n")
parts = []
for s, n in SHOTS:
    pat = f'{CL}/%04d.jpg' if s == 's6' else f'{FR}/{s}_%04d.jpg'; q = f'{tmp}/{s}.mp4'; parts.append(q)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', pat, '-frames:v', str(n), '-vf', 'scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,format=yuv420p', '-c:v', 'libx264', '-crf', '26', '-preset', 'medium', q], check=True)
open(f'{tmp}/p.txt', 'w').write(''.join(f"file '{q}'\n" for q in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/p.txt', '-i', wv, '-c:v', 'copy', '-af', AF, '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT], check=True)
print('wrote', OUT, round(DUR, 2))
