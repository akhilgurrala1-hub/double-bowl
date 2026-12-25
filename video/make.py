"""Films the real app into double-bowl.mp4 and double-bowl.srt.
Needs the app on http://127.0.0.1:8137, Google Chrome, an Apple Silicon Mac, and: playwright imageio-ffmpeg mlx-audio soundfile numpy.
Usage: python make.py <folder for the voice clips> [first beat, last beat to film for a quick look]"""
import sys, io, hashlib, subprocess, pathlib
import numpy as np, soundfile as sf, imageio_ffmpeg
from mlx_audio.tts.utils import load_model
from playwright.sync_api import sync_playwright
from script import BEATS, STAGE

HERE, MODELS, FPS, APP = pathlib.Path(__file__).parent, pathlib.Path(sys.argv[1]), 30, 'http://127.0.0.1:8137/'
FIRST, LAST = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (0, len(BEATS) - 1)
OUT = HERE / ('look.mp4' if len(sys.argv) > 3 else 'double-bowl.mp4')

voice = None
def speak(text):
    global voice
    f = MODELS / f'{hashlib.md5(('UK_Charlotte ' + text).encode()).hexdigest()}.wav'
    if not f.exists():
        voice = voice or load_model('mlx-community/Ming-3.0-tts-0.5B-bf16'); rate = voice.sample_rate
        a = np.concatenate([np.array(r.audio).reshape(-1) for r in voice.generate(text=text, voice='UK_Charlotte')])
        loud = np.flatnonzero(np.abs(a) > .01); sf.write(f, a[max(0, loud[0] - 600):loud[-1] + 1800], rate)
    return sf.read(f)

ease = lambda t: t * t * (3 - 2 * t)
class Film:
    def __init__(s, page): s.p, s.t, s.v, s.tw, s.dirty = page, 0, dict(x=640., y=320., z=1., cx=1100., cy=560., cur=0., sc=0., card=0., ring=1.), {}, True
    @property
    def f(s): return s.p.frame(name='app')
    def to(s, dur, **k):
        for n, v in k.items(): s.tw[n] = (s.v[n], float(v), s.t, dur)
    def goal(s, n): return s.tw[n][1] if n in s.tw else s.v[n]
    def box(s, sel): return s.f.evaluate('([q, end]) => { const e = typeof q === "string" ? document.querySelector(q) : 0, r = e.getBoundingClientRect(), fixed = e.closest("dialog"); return [r.x, r.y + (fixed ? 0 : scrollY - end), r.width, r.height]; }', [sel, s.goal('sc')])
    # steps used by script.py
    def open(s, page): s.p.evaluate('u => new Promise(r => { const f = document.querySelector("iframe"); f.onload = r; f.src = u; })', APP + page); s.p.wait_for_timeout(700); s.jump(sc=0, x=640, y=320, z=1)
    def jump(s, **k): [s.tw.pop(n, 0) for n in k]; s.v.update({n: float(v) for n, v in k.items()}); s.dirty = True
    def cam(s, sel, z, dur=1.0): x, y, w, h = s.box(sel); s.to(dur, x=x + w / 2, y=y + h / 2, z=z)
    def wide(s, dur=1.0): s.to(dur, x=640, y=320, z=1)
    def scroll(s, sel, dur=1.0, above=30): _, y, _, _ = s.box(sel); s.to(dur, sc=max(0, y + s.goal('sc') - above))
    def move(s, sel, dur=.6): x, y, w, h = s.box(sel); s.to(dur, cx=x + min(w * .6, w - 12), cy=y + h * .6, cur=1)
    def click(s, sel): s.f.evaluate('q => document.querySelector(q).click()', sel); s.p.wait_for_timeout(250); s.v['ring'] = 0; s.to(.4, ring=1); s.dirty = True
    def set(s, sel, val): s.f.evaluate('([q, v]) => { const e = document.querySelector(q); e.value = v; for (const n of ["input", "change"]) e.dispatchEvent(new Event(n, { bubbles: true })); }', [sel, val]); s.dirty = True
    def js(s, code): s.f.evaluate(code); s.p.wait_for_timeout(150); s.dirty = True
    def card(s, html, dur=.35): s.p.evaluate('h => document.querySelector("#card").innerHTML = h', html); s.to(dur, card=1); s.dirty = True
    def on(s, sel): s.p.evaluate('q => document.querySelectorAll(q).forEach(e => e.classList.add("on"))', sel); s.dirty = True
    def nocard(s, dur=.35): s.to(dur, card=0)
    def frame(s):
        for n, (a, b, t0, d) in list(s.tw.items()):
            k = min(1, (s.t - t0) / d) if d else 1; s.v[n] = a + (b - a) * ease(k); s.dirty = True
            if k >= 1: del s.tw[n]
        if s.dirty: s.p.evaluate('v => draw(v)', s.v); s.last = s.p.screenshot(type='jpeg', quality=96); s.dirty = False
        return s.last

def main():
    clips = [speak(b.get('say', b['text'])) for b in BEATS]; rate = clips[0][1]
    lens = [round((len(a) / rate + b.get('gap', .45)) * FPS) / FPS for (a, _), b in zip(clips, BEATS)]
    pad = [np.concatenate([a, np.zeros(max(0, round(n * rate) - len(a)))])[:round(n * rate)] for (a, _), n in zip(clips, lens)]
    sf.write(MODELS / 'voice.wav', np.concatenate(pad[FIRST:LAST + 1]), rate)
    t, srt, st = 0, [], lambda x: f'{int(x // 3600):02}:{int(x // 60 % 60):02}:{int(x % 60):02},{int(x % 1 * 1000):03}'
    for i, (b, n) in enumerate(zip(BEATS, lens)): srt.append(f"{i + 1}\n{st(t)} --> {st(t + n - .1)}\n{b['text']}\n"); print(f'{i:2} {t:6.1f} {n:5.1f}  {b["text"]}'); t += n
    print(f'length {t:.1f} s'); assert t < 178, 'the limit is three minutes'
    if OUT.name != 'look.mp4': (HERE / 'double-bowl.srt').write_text('\n'.join(srt))
    ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-r', str(FPS), '-i', '-', '-i', str(MODELS / 'voice.wav'),
        '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-vf', 'scale=out_range=tv:out_color_matrix=bt709,format=yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-af', 'loudnorm=I=-16:TP=-1.5,aresample=48000', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', str(OUT)], stdin=subprocess.PIPE)
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel='chrome'); cx = br.new_context(viewport=dict(width=1920, height=1080), reduced_motion='reduce')
        cx.add_init_script('{ let s = 20261225; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }')   # the same made-up traffic on every take
        cx.route('**/__stage', lambda r: r.fulfill(content_type='text/html', body=STAGE)); pg = cx.new_page(); pg.on('pageerror', lambda e: print('PAGE ERROR', e)); pg.goto(APP + '__stage'); film = Film(pg); done = 0
        for i, (b, n) in enumerate(zip(BEATS, lens)):
            steps = sorted(b.get('do', []), key=lambda x: x[0]); shoot = FIRST <= i <= LAST; pg.evaluate('t => document.querySelector("#cap span").textContent = t', b['text']); film.dirty = True; t0 = done / FPS
            for k in range(round(n * FPS)):
                film.t = t0 + k / FPS
                while steps and steps[0][0] <= k / FPS: steps.pop(0)[1](film)
                if shoot: ff.stdin.write(film.frame())
                else:   # skipped beats still run their steps, so later beats start from the right place
                    for m, (_, e, s0, d) in list(film.tw.items()):
                        if film.t >= s0 + d: film.v[m] = e; del film.tw[m]
                    film.p.evaluate('v => draw(v)', film.v) if k % 15 == 0 else None
            assert not steps, f'beat {i} has steps after its end: {[x[0] for x in steps]}, length {n}'
            done += round(n * FPS)
        br.close()
    ff.stdin.close(); assert ff.wait() == 0; print('wrote', OUT)
main()
