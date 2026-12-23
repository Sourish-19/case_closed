"""Builds the trailer soundtrack (voice, ducked music, ambience, SFX) with one ffmpeg call."""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'
A = HERE + '../../assets/audio/'
T = HERE + 'captures/'
DUR = 44.0

inputs, chains = [], []          # ffmpeg -i list, per-input filter chains
vo, sfx, mus, amb = [], [], [], []

def add(path, at, vol=1.0, bus=sfx, ss=None, t=None, extra=''):
    i = len(inputs)
    opts = []
    if ss is not None: opts += ['-ss', str(ss)]
    if t is not None: opts += ['-t', str(t)]
    inputs.append(opts + ['-i', A + path])
    ms = int(round(at * 1000))
    f = f'[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={vol}{extra},adelay={ms}|{ms}[s{i}]'
    chains.append(f); bus.append(f'[s{i}]')

# ---- voices (exact script lines)
V = 'voice/'
for path, at, kw in [
    ('detective/detective_7ff49556.ogg', 0.5, {}), ('detective/detective_7ae17550.ogg', 5.1, {}), ('detective/detective_9a876a98.ogg', 7.8, {}),
    ('rowan/rowan_5be168bb.ogg', 11.6, {}), ('rowan/rowan_8d234e22.ogg', 16.5, {}), ('detective/detective_a14148ab.ogg', 20.55, {}),
    ('detective/detective_8f20aaa3.ogg', 25.6, {'ss': 2.55, 't': 1.85, 'extra': ',afade=t=out:st=1.7:d=0.15'}),
    ('edgar/edgar_89b7b9d1.ogg', 28.3, {}), ('walter/walter_3bbb0e0c.ogg', 30.4, {}), ('alden/alden_25fb8b33.ogg', 34.55, {}),
    ('detective/detective_aa935302.ogg', 37.1, {}),
]:
    add(V + path, at, 1.0, vo, **kw)

# ---- music: dark bed for the prologue, the title theme lands on the logo
add('music/tension.ogg', 0.0, 0.55, mus, t=16.2, extra=',afade=t=in:st=0:d=1.2,afade=t=out:st=15.4:d=0.8')
add('music/title.ogg', 16.0, 0.62, mus, ss=1.75, t=28.0, extra=',afade=t=in:st=0:d=0.05,afade=t=out:st=26.4:d=1.6')

# ---- ambience over the storm
add('ambience/rain.ogg', 0.0, 0.55, amb, t=12.0, extra=',afade=t=in:st=0:d=0.8,afade=t=out:st=10.8:d=1.2')
add('ambience/thunder.ogg', 0.15, 0.7, amb, t=6.0, extra=',afade=t=out:st=5.0:d=1.0')
add('ambience/rain.ogg', 20.4, 0.22, amb, ss=30, t=5.0, extra=',afade=t=in:st=0:d=0.6,afade=t=out:st=4.2:d=0.8')   # rain on the office window

# ---- footsteps while the fox walks
t, k = 11.67, 0
while t < 14.67:
    add(f'sfx/step_stone_{k % 6}.ogg', t, 0.32); t += 0.3; k += 1
t = 20.45
while t < 22.95:
    add(f'sfx/step_carpet_{k % 6}.ogg', t, 0.32); t += 0.3; k += 1

# ---- UI and world sounds, timed to the captured frames
for c in [11.4, 20.4, 25.4, 28.2, 32.5]: add('sfx/ui_click.ogg', c, 0.38)          # caption plates
add('sfx/door_open.ogg', 15.0, 0.55)                                                 # into Elias's office
add('sfx/book_close.ogg', 16.0, 0.95); add('sfx/latch.ogg', 16.02, 0.5)               # the title hit
add('sfx/ui_open.ogg', 23.2, 0.45); add('sfx/evidence.ogg', 23.38, 0.8); add('sfx/paper_land_1.ogg', 23.42, 0.45)
add('sfx/book_open.ogg', 25.4, 0.7); add('sfx/page_2.ogg', 27.03, 0.6)                # notebook, suspects tab
for f in [33, 39, 44, 49, 54, 59, 78, 84]: add('sfx/ui_hover.ogg', 32.5 + (f - 33) / 30, 0.42)   # choice highlight moves
for f in [64, 94]: add('sfx/ui_confirm.ogg', 32.5 + (f - 33) / 30, 0.5)
add('sfx/page_1.ogg', 36.8, 0.5)
add('sfx/book_close.ogg', 41.7, 0.6)                                                 # credits stamp

def bus(lst, name):
    return f'{"".join(lst)}amix=inputs={len(lst)}:normalize=0:duration=longest[{name}]'

g = chains + [bus(vo, 'vo'), bus(mus, 'mu'), bus(sfx, 'fx'), bus(amb, 'am'),
     '[vo]apad=whole_dur=%s,asplit=2[vo1][vosc]' % DUR,
     '[mu][vosc]sidechaincompress=threshold=0.025:ratio=8:attack=15:release=420:makeup=1[mud]',
     '[vo1][mud][fx][am]amix=inputs=4:normalize=0:duration=longest,atrim=0:%s,afade=t=out:st=%s:d=0.5,loudnorm=I=-14:TP=-1.5:LRA=11[out]' % (DUR, DUR - 0.5)]
cmd = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error']
for x in inputs: cmd += x
cmd += ['-filter_complex', ';'.join(g), '-map', '[out]', '-ar', '48000', '-c:a', 'pcm_s16le', T + 'mix.wav']
subprocess.run(cmd, check=True)
print('inputs', len(inputs))
