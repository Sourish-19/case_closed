// Voice lines. Every spoken line is identified by speaker + a fingerprint of its exact text, so a recording only
// plays for the words it was made for: edit a line and its old take stops matching (the line falls back to blips).
// Recordings live in assets/audio/voice/<speaker>/<id>.ogg (or .mp3 / .wav), one folder per character; see script/voice/VOICES.md.
import { STORY, type Line } from './story';
import { ROWAN, CONTEXT, EVIDENCE, lines as mdLines, type Evidence } from './content';

export function voiceId(who: string, text: string) {
  let h = 5381;                                   // djb2 over UTF-16 code units
  for (let i = 0; i < text.length; i++) h = ((h << 5) + h + text.charCodeAt(i)) >>> 0;
  return `${who}_${h.toString(16).padStart(8, '0')}`;
}

// recorded takes present in the folder (Vite picks up new files on reload)
const FILES = import.meta.glob('../../assets/audio/voice/**/*.{ogg,mp3,wav}', { query: '?url', import: 'default', eager: true }) as Record<string, string>;
const TAKES: Record<string, string> = {};
for (const [p, url] of Object.entries(FILES)) TAKES[p.split('/').pop()!.replace(/\.(ogg|mp3|wav)$/, '')] = url;
export const take = (who: string, text: string) => TAKES[voiceId(who, text)] ?? null;
export const takeCount = () => Object.keys(TAKES).length;
// recorded evidence (the office recorder): the spoken words are the body after the timestamp the LCD already shows
export const RECORDED: Record<string, string> = { voice_message: 'elias' };
export const recorderWords = (e: Evidence) => e.body.replace(/^\d{1,2}:\d{2}\.\s*/, '').trim();

// every spoken line in the game, for the voice sheet (script/voice/lines.csv)
export function allLines() {
  const out: { id: string; who: string; mood: string; text: string; where: string }[] = [];
  const seen = new Set<string>();
  const add = (who: string, mood: string, text: string, where: string) => {
    if (!text) return; const id = voiceId(who, text); if (seen.has(id)) return; seen.add(id);
    out.push({ id, who, mood: mood || 'neutral', text, where });
  };
  const L = (ls: Line[] | undefined, where: string) => (ls ?? []).forEach(([w, m, t]) => add(w, m, t, where));
  for (const s of STORY.prologue.scenes) L(s.lines, `Backstory ${s.title}`);
  for (const a of STORY.opening.answers) L(a.say, `Phone call: ${a.q}`);
  L(STORY.opening.continuation, 'Phone call');
  for (const c of ROWAN.menu) c.answer.forEach(l => add(l.who, l.mood, l.text, `Lobby briefing: ${c.q}`));
  ROWAN.tutorial.forEach(l => add(l.who, l.mood, l.text, 'Tutorial'));
  for (const sec of ['coat', 'clock']) CONTEXT(sec).forEach(l => add(l.who, l.mood, l.text, `Archivist office: ${sec}`));
  for (const [rid, r] of Object.entries(STORY.rooms as Record<string, any>)) if (rid !== '_source') for (const h of r.hotspots ?? []) { L(h.say, `${r.name}: ${h.label}`); L(h.else, `${r.name}: ${h.label}`); }
  L(STORY.annexScene.before, 'Annex discovery'); L(STORY.annexScene.after, 'Annex discovery');
  const R = STORY.characters.rowan;
  add('rowan', 'neutral', R.greeting, 'Rowan: greeting'); add('rowan', 'concerned', R.missing, 'Rowan: request without proof');
  for (const q of R.requests) { add('rowan', 'neutral', q.say, `Rowan: ${q.q}`); if (q.else) add('rowan', 'concerned', q.else, `Rowan: ${q.q} (not yet)`); L(q.then, `Rowan: ${q.q}`); }
  add('rowan', 'think', R.next.before, 'Rowan: what next (before)'); add('rowan', 'think', R.next.after, 'Rowan: what next (after)');
  for (const who of ['alden', 'walter', 'clara', 'edgar']) {
    const c = STORY.characters[who];
    add(who, 'neutral', c.greeting, `${c.name}: greeting`); add(who, 'sad', c.greetingDeath, `${c.name}: greeting after the death`);
    if (c.guardFlag) add(who, 'concerned', STORY.universal.guardedGreeting, `${c.name}: guarded`);
    for (const t of c.topics) { if (t.line) add('detective', 'neutral', t.line, `${c.name}: ${t.q}`); add(who, 'neutral', t.say, `${c.name}: ${t.q}`); }
    for (const p of c.present) add(who, 'neutral', p.say, `${c.name}: shown ${p.items.join('/')}`);
    add(who, 'neutral', c.fallback, `${c.name}: unrelated evidence`); add(who, 'neutral', c.leave, `${c.name}: leave`);
  }
  const E = STORY.endings;
  L(E.A.lines, 'Ending A'); L(E.B.lines, 'Ending B'); L(E.C.extra, 'Ending C'); for (const x of E.epilogue) L([x.line], 'Epilogue');
  for (const [who, x] of Object.entries(STORY.extras as Record<string, any>)) if (who !== '_source') add(who, 'neutral', x.line, `Background: ${x.name}`);
  const D = STORY.doorLines;
  L([D.briefingLocked, D.rowanLocked], 'Doors: locked'); for (const [r, l] of Object.entries(D.arrive as Record<string, Line>)) L([l], `Arriving: ${r}`);
  for (const [k, who] of Object.entries(RECORDED)) if (EVIDENCE[k]) add(who, 'neutral', recorderWords(EVIDENCE[k]), `Evidence: ${EVIDENCE[k].title} (office recorder)`);
  void mdLines;
  return out;
}
