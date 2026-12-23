"""Generate every voice line with VoiceStudio (local MCP server, VoxCPM2 engine — commercial OK).

Reads script/voice/lines.csv (exported from the game, so file names match what the game looks for) and writes
assets/audio/voice/<speaker>/<id>.ogg. A designed voice is only a description, so VoxCPM2 re-imagines the speaker on every
line; to keep each character's voice identical, every character gets ONE reference sample (art/src/voice_refs/<who>.wav,
the Detective's is the take you approved) and is cloned from it. All lines are generated from the clone.
Lines that already have a file are skipped, so the script can be stopped and re-run at any time.
Refuses to run unless the active TTS engine is VoxCPM2.

    python art/gen_voices.py            # all missing lines, key scenes first
    python art/gen_voices.py --steps 16 # faster, slightly lower quality
    python art/gen_voices.py --rest 20  # pause between lines so a laptop GPU stays cool
"""
import base64, csv, json, os, subprocess, sys, tempfile, time, urllib.request
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # project root (tools/art/..)
CSV = os.path.join(ROOT, 'script', 'voice', 'lines.csv')
OUT = os.path.join(ROOT, 'assets', 'audio', 'voice')
def out_path(f):                                       # one folder per character: assets/audio/voice/<speaker>/<file>
    return os.path.join(OUT, f.rsplit('_', 1)[0], f)
URL = 'http://127.0.0.1:3900/mcp/'
STEPS = int(sys.argv[sys.argv.index('--steps') + 1]) if '--steps' in sys.argv else 32
REST = int(sys.argv[sys.argv.index('--rest') + 1]) if '--rest' in sys.argv else 0   # seconds of GPU rest between lines (laptops: keeps heat down)

# voice design (VoiceStudio vocabulary: gender, age, pitch, accent) + manner used as per-line direction
CAST = {
    'detective': ('CC - The Detective', 'middle-aged male, low pitch, british accent',
                  'dry, observant, understated; warm low voice with a hint of wry humour; never theatrical'),
    'rowan': ('CC - Rowan', 'middle-aged male, very low pitch, british accent',
              'practical, patient, concise police inspector; calm, steady authority'),
    'alden': ('CC - Alden', 'elderly male, moderate pitch, british accent',
              'formal, precise, economical academic; clipped, increasingly defensive'),
    'walter': ('CC - Walter', 'elderly male, low pitch, british accent',
               'plain-spoken, tired, protective night watchman; weary warmth'),
    'clara': ('CC - Clara', 'young adult female, moderate pitch, british accent',
              'precise, articulate researcher; hurt but composed, never helpless'),
    'edgar': ('CC - Edgar', 'young adult male, moderate pitch, british accent',
              'dry, cautious journalist; wry, guarded, careful with words'),
    'npc_warden_wolf': ('CC - Warden B', 'middle-aged male, very low pitch, deep gravelly voice, british accent', 'deep-voiced, gruff night warden; slow, blunt, dutiful'),   # B: the first design came out too high
    'npc_clerk_beaver': ('CC - Clerk', 'middle-aged female, moderate pitch, british accent', 'earnest, slightly anxious office clerk; quick and eager to help'),
    'npc_librarian_cat': ('CC - Librarian', 'elderly female, moderate pitch, british accent', 'prim, kindly librarian; soft, precise, faintly stern'),
    'npc_janitor_raccoon': ('CC - Janitor', 'elderly male, low pitch, british accent', 'tired, plain-spoken janitor; dry and unbothered'),
    'elias': ('CC - Elias', 'middle-aged male, moderate pitch, british accent',
              'scholarly archivist, dedicated and a little self-important; quick, matter-of-fact recorded phone message'),
}
FEMALE = {'clara', 'npc_clerk_beaver', 'npc_librarian_cat'}
# voices picked by ear: use this saved VoiceStudio profile as-is for the character (no new reference or clone)
CHOSEN = {'alden': 'CC - Alden (locked)'}
MOOD = {'neutral': '', 'concerned': 'quietly concerned', 'sad': 'subdued and sorrowful', 'think': 'thoughtful and measured',
        'determined': 'firm and resolute', 'surprised': 'surprised', 'doubtful': 'doubtful, wry', 'resolute': 'resolute, quietly certain',
        'angry': 'tense, controlled anger', 'smirk': 'dry, faintly amused'}
NARRATION = 'quiet, understated late-night narration; warm, dry, reflective; never theatrical'
REFS = os.path.join(ROOT, 'tools', 'art', 'src', 'voice_refs')
PRIORITY = ['Backstory', 'Phone call', 'Lobby briefing', 'Tutorial', 'Annex discovery', 'Ending', 'Epilogue', 'Rowan']


class MCP:
    def __init__(self):
        self.sid = None; self.n = 0; self.init()

    def post(self, body, timeout=60):
        h = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream', 'X-OmniVoice-Client-Id': 'claude'}
        if self.sid: h['mcp-session-id'] = self.sid
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=h, method='POST')
        with urllib.request.urlopen(req, timeout=timeout) as r:
            sid = r.headers.get('mcp-session-id'); text = r.read().decode('utf-8')
        if sid: self.sid = sid
        for line in text.splitlines():
            if line.startswith('data: '): return json.loads(line[6:])
        return json.loads(text) if text.strip() else None

    def init(self):
        self.sid = None
        self.post({'jsonrpc': '2.0', 'id': 0, 'method': 'initialize', 'params': {'protocolVersion': '2025-03-26', 'capabilities': {}, 'clientInfo': {'name': 'claude', 'version': '1.0'}}})
        self.post({'jsonrpc': '2.0', 'method': 'notifications/initialized'})

    def call(self, tool, args, timeout=900):
        self.n += 1
        for attempt in range(2):
            try:
                d = self.post({'jsonrpc': '2.0', 'id': self.n, 'method': 'tools/call', 'params': {'name': tool, 'arguments': args}}, timeout)
            except Exception as e:                                  # session dropped / backend restarted: reconnect once
                if attempt: raise
                print('  reconnecting:', e, flush=True); time.sleep(3); self.init(); continue
            if 'error' in d: raise RuntimeError(d['error'])
            r = d['result']
            if r.get('isError'): raise RuntimeError(r['content'][0]['text'][:300])
            return json.loads(r['content'][0]['text'])


def pitch(wav_bytes):
    """median voiced pitch (Hz) of a WAV, to check a reference is the right gender before cloning it"""
    p = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], input=wav_bytes, capture_output=True)
    a = np.frombuffer(p.stdout, np.int16).astype(float); sr = 16000; f0 = []
    for i in range(0, len(a) - 1024, 512):
        w = a[i:i + 1024]
        if np.sqrt((w ** 2).mean()) < 300: continue
        w = w - w.mean(); c = np.correlate(w, w, 'full')[1023:]; lo, hi = sr // 400, sr // 70
        k = lo + int(np.argmax(c[lo:hi]))
        if c[k] > 0.3 * c[0]: f0.append(sr / k)
    return float(np.median(f0)) if f0 else 0.0


def main():
    os.makedirs(OUT, exist_ok=True)
    vs = MCP()
    eng = vs.call('list_engines', {})['tts']
    if eng['active'] != 'voxcpm2':
        sys.exit(f"Active TTS engine is {eng['active']!r}, not voxcpm2 (commercial OK). Select VoxCPM2 in VoiceStudio Settings > Models > TTS.")
    voices = {v['name']: v['id'] for v in vs.call('list_voices', {})}
    rows = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
    os.makedirs(REFS, exist_ok=True)
    prof = {}
    for who, (name, desc, manner) in CAST.items():
        if who in CHOSEN:
            if CHOSEN[who] not in voices: sys.exit(f'Chosen profile {CHOSEN[who]!r} for {who} not found in VoiceStudio')
            prof[who] = voices[CHOSEN[who]]; print('using chosen', CHOSEN[who], prof[who], flush=True); continue
        ref = os.path.join(REFS, f'{who}.wav'); ref_txt = ref[:-4] + '.txt'
        if not os.path.exists(ref):                         # one sample in the designed voice, the character's longest line, in their manner
            if name not in voices:
                voices[name] = vs.call('design_voice', {'name': name, 'description': desc, 'language': 'English'}, 600)['profile_id']
            line = max((r['line'] for r in rows if r['character'] == who), key=len)
            female = who in FEMALE
            for attempt in range(3):                        # the voice description goes INTO the direction, or the manner overrides gender/age
                hint = ('clearly a woman\'s voice; ' if female else 'clearly a man\'s voice; ') if attempt else ''
                res = vs.call('generate_speech', {'text': line, 'profile_id': voices[name], 'language': 'English', 'instruct': f'{hint}{desc}; {manner}', 'steps': STEPS, 'trim_engine_silence': True})
                audio = base64.b64decode(res['wav_base64']); hz = pitch(audio)
                ok = hz > 165 if female else 0 < hz < 165
                print(f'reference {who} try {attempt + 1}: {hz:.0f} Hz {"ok" if ok else "wrong range, retrying"}', flush=True)
                if ok: break
            open(ref, 'wb').write(audio); open(ref_txt, 'w', encoding='utf-8').write(line)
        clone = name + (' (locked)' if who == 'detective' else ' (locked v2)')   # v2: earlier clones were made from references that lost their gender
        if clone not in voices:                             # the clone reproduces that exact timbre on every line
            text = open(ref_txt, encoding='utf-8').read() if os.path.exists(ref_txt) else ''
            voices[clone] = vs.call('clone_voice', {'name': clone, 'ref_audio_base64': base64.b64encode(open(ref, 'rb').read()).decode(),
                                                    'ref_text': text, 'language': 'English'}, 600)['profile_id']
            print('cloned', clone, voices[clone], flush=True)
        prof[who] = voices[clone]

    rank = lambda r: next((i for i, p in enumerate(PRIORITY) if r['where in the game'].startswith(p)), len(PRIORITY))
    todo = sorted((r for r in rows if not os.path.exists(out_path(r['file']))), key=rank)
    print(f'{len(rows)} lines, {len(rows) - len(todo)} done, {len(todo)} to generate (steps {STEPS})', flush=True)
    t0 = time.time()
    for i, r in enumerate(todo, 1):
        who = r['character']; narr = r['where in the game'].startswith('Backstory')
        direction = 'quiet, reflective narration' if narr else MOOD.get(r['mood'], '')   # light touch: heavy direction pulls a clone off its voice
        t = time.time()
        try:
            args = {'text': r['line'], 'profile_id': prof[who], 'language': 'English', 'steps': STEPS, 'trim_engine_silence': True}
            if direction: args['instruct'] = direction
            res = vs.call('generate_speech', args)
        except Exception as e:
            print(f'[{i}/{len(todo)}] FAILED {r["file"]}: {e}', flush=True); continue
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f: f.write(base64.b64decode(res['wav_base64'])); wav = f.name
        # trim both ends, level to -16 LUFS, Ogg Vorbis mono 48 kHz
        os.makedirs(os.path.dirname(out_path(r['file'])), exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-af',
                        'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,loudnorm=I=-16:TP=-1.5:LRA=11',
                        '-ar', '48000', '-ac', '1', '-c:a', 'libvorbis', '-q:a', '5', out_path(r['file'])], check=True)
        os.unlink(wav)
        el = time.time() - t0; eta = el / i * (len(todo) - i)
        print(f'[{i}/{len(todo)}] {who:9} {time.time() - t:5.0f}s  {r["file"]}  "{r["line"][:50]}"  ETA {eta / 60:.0f} min', flush=True)
        if REST: time.sleep(REST)
    print('done', flush=True)


if __name__ == '__main__':
    main()
