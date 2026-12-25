import Phaser from 'phaser';
import * as Menus from './menus';
import { closeBook, openBook, turnPage } from './book';
import * as Loading from './loading';
import * as Audio from './audio';
import { take, allLines, takeCount, RECORDED, recorderWords, voiceId } from './voice';
import { CONTEXT, EVIDENCE, ROWAN } from './content';
import { S, STORY, KEY_OF, apply, cond, judge, load as loadStory, presentable, reset as resetStory, save as saveStory, shuffled, type Line, type Theory } from './story';

// custom cursor: the hand dips while the mouse is held, then sparkles for a moment on release (CSS swaps the images)
{
  const root = document.documentElement; let rel = 0;
  addEventListener('pointerdown', e => { if (e.pointerType !== 'mouse') return; clearTimeout(rel); root.classList.remove('cur-release'); root.classList.add('cur-press'); }, true);
  addEventListener('pointerup', e => { if (e.pointerType !== 'mouse') return; root.classList.remove('cur-press'); root.classList.add('cur-release'); rel = window.setTimeout(() => root.classList.remove('cur-release'), 220); }, true);
  addEventListener('blur', () => root.classList.remove('cur-press', 'cur-release'));
}

// Rooms switch in-page through their doors (Production Script 04 scene graph); ?room=<id> still opens a room directly for testing
// address-bar options (?room=, ?touch, ?loading) and console handles are for the development server only; the published game ignores them
const DEV = import.meta.env.DEV;
const Q = DEV ? new URLSearchParams(location.search) : new URLSearchParams();
if (!DEV && (location.search || location.hash)) history.replaceState(null, '', location.pathname);   // keep the address clean
const URL_ROOM = Q.get('room');
// asset protection: no right-click menu, no dragging images out, no text selection, no long-press "save image", no save / view-source / print shortcuts.
// Text boxes (the bug report) keep normal editing. This stops casual copying only: anything a browser downloads can still be found by someone determined.
const editable = (t: EventTarget | null) => !!(t as Element | null)?.closest?.('textarea, input, [contenteditable="true"]');
for (const ev of ['contextmenu', 'dragstart', 'selectstart']) addEventListener(ev, e => { if (!editable(e.target)) e.preventDefault(); });
addEventListener('keydown', e => { const k = e.key.toLowerCase(); if ((e.ctrlKey || e.metaKey) && !e.altKey && (k === 's' || k === 'u' || k === 'p') && !editable(e.target)) e.preventDefault(); }, true);
let ROOM = URL_ROOM || 'corridor_and_entrance';
let ARRIVE: string | null = null;                             // name of the room we came from (picks the spawn point)
let W = 744, H = 272;
const SCALE = 2;                                              // room.json coordinates are 2x the background art
const VW = 744, VH = 272;                                     // every room is shown through the same 744x272 view
const CHAR = 2;                                               // character scale (2x everywhere)
const CAST = ['detective', 'rowan', 'alden', 'walter', 'clara', 'edgar'];
// background people (the NPC kit): they stand beside exits that have no door drawn, so the way through reads; no dialogue, just solid
const EXTRAS: Record<string, { who: string; pos: [number, number]; face: string }[]> = {
  corridor_and_entrance: [{ who: 'npc_warden_wolf', pos: [164, 308], face: 'right' }, { who: 'npc_clerk_beaver', pos: [612, 300], face: 'right' }],
  library___main_hall: [{ who: 'npc_librarian_cat', pos: [272, 278], face: 'right' }],   // in front of the table, clear of it
  restricted_archive: [{ who: 'npc_janitor_raccoon', pos: [276, 258], face: 'right' }],
};
// background life. Routines loop: go = walk to a point (open floor, clear of doors), wait = stand facing a way for a while.
// Suspects stay on their authored spots (story framework: no daily schedules); they only glance around and turn to the detective.
type LifeStep = { go?: [number, number]; wait?: number; face?: string };
const ROUTINES: Record<string, LifeStep[]> = {
  npc_warden_wolf: [{ wait: 4000, face: 'right' }, { wait: 2500, face: 'left' }, { wait: 3000, face: 'right' }, { wait: 2000, face: 'up' }],   // guards the Security Room door: stays put, looks around
  npc_clerk_beaver: [{ wait: 3500, face: 'right' }, { wait: 2500, face: 'up' }, { go: [580, 300] }, { wait: 3200, face: 'left' }, { go: [612, 300] }, { wait: 2500, face: 'up' }],
  npc_librarian_cat: [{ wait: 3000, face: 'right' }, { go: [206, 278] }, { wait: 4500, face: 'up' }, { wait: 1500, face: 'left' }, { go: [272, 278] }],
  walter: [{ wait: 4000, face: 'left' }, { go: [430, 262] }, { wait: 4500, face: 'up' }, { go: [520, 258] }, { wait: 3000, face: 'up' }, { go: [480, 252] }, { wait: 3500, face: 'left' }],   // on duty: monitors, shift board, back to his post
  npc_janitor_raccoon: [{ wait: 3500, face: 'right' }, { go: [300, 238] }, { go: [300, 212] }, { wait: 3500, face: 'left' }, { wait: 2500, face: 'up' }, { go: [300, 238] }, { go: [276, 258] }],
};
const ROSTER = [...CAST, ...new Set(Object.values(EXTRAS).flat().map(e => e.who))];
document.documentElement.style.setProperty('--rw', String(VW)); document.documentElement.style.setProperty('--rh', String(VH));
type Rect = [number, number, number, number];
type RoomData = {
  furniture?: number[][];                // [x, y, w, h, flag]: 1 = stand just behind (low table), 2 = has an overlay sprite (walk behind it)
  props?: { name: string; file: string; x: number; y: number; w: number; h: number; depth: number; if?: string; block?: Rect; over?: number }[];   // if: story condition to show it; block: floor it covers
  depthScale?: [number, number, number, number];
  size?: [number, number]; walkable: [number, number][]; collision: Rect[];
  occluders: { rect: Rect; depth: number }[]; doors: { to: string; rect: Rect }[];
  interactions: { label: string; rect: Rect }[]; spawns: Record<string, [number, number, string]>;
};
type Hot = { label: string; rect: Rect; evidence?: string; more?: string[]; say?: Line[]; context?: string; do?: string[]; if?: string; else?: Line[] };
type Anim = { file: string; frameWidth: number; frameHeight: number; frames: number; fps: number; footAnchor: [number, number] };
type CharData = { id: string; walkSpeed1x: { side: number; vertical: number }; animations: Record<string, Anim> };

const $ = (id: string) => document.getElementById(id)!;
const DEFAULTS = { music: true, sound: true, musicVol: 0.6, soundVol: 0.8, subtitles: true, textSpeed: 3, reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches, largeText: false };
const settings = Object.assign({ ...DEFAULTS }, (() => { try { return JSON.parse(localStorage.getItem('cc_settings') || '{}'); } catch { return {}; } })());
for (const k of ['musicVol', 'soundVol'] as const) if (settings[k] > 1) settings[k] = settings[k] / 5;   // older saves stored 1-5 pips
const saveSettings = () => { Audio.apply(settings); try { localStorage.setItem('cc_settings', JSON.stringify(settings)); } catch { /* storage blocked */ } };
Audio.apply(settings);
// rain heard in each room (it rains all night); louder where there are windows
type Floor = 'wood' | 'stone' | 'carpet';
const FLOOR: Record<string, Floor> = { corridor_and_entrance: 'stone', library___main_hall: 'wood', security_room: 'stone', restricted_archive: 'stone', old_records_annex: 'wood', archivists_office: 'wood' };   // what each room's floor is made of (from the room art)
// rugs on reddish wood floors can't be told apart by colour, so they are outlined (room coordinates, traced from the art)
const CARPET: Record<string, Rect[]> = { library___main_hall: [[344, 200, 92, 80]], archivists_office: [[232, 160, 364, 112]], old_records_annex: [[180, 234, 406, 86]] };
const STEP_VOL: Record<Floor, number> = { wood: 0.2, stone: 0.3, carpet: 0.22 };   // matched by ear-level measurement: carpet stays a little softer
const RAIN: Record<string, number> = { archivists_office: 0.5, corridor_and_entrance: 0.3, library___main_hall: 0.32, security_room: 0.14, restricted_archive: 0.12, old_records_annex: 0.36 };
const storyMusic = () => Audio.music(S.phase === 'death' ? 'tension' : 'investigation');
const state = { busy: false, tutorial: false, fox: null as [number, number] | null };
if (DEV) { (window as any).state = S; (window as any).story = { S, cond }; (window as any).inspect = (id: string) => inspect(id); }   // debug handles (dev server only)

const roomInfo = (id = ROOM) => STORY.rooms[id] ?? { name: id, npcs: [], hotspots: [] };
const roomByName = (name: string) => Object.keys(STORY.rooms).find(k => k !== '_source' && STORY.rooms[k].name.replace('’', "'") === name.replace(/\s*\(.*\)$/, '').replace('’', "'"));
const setRoomLabel = () => { $('room').textContent = (roomInfo().name ?? ROOM).toUpperCase(); };

// ------------------------------------------------------------------ DOM overlays
function toast(msg: string, icon?: string) {   // notification: optional kit icon or evidence art beside the text
  const t = $('toast'); t.innerHTML = ''; if (icon) t.appendChild(Object.assign(document.createElement('img'), { src: icon, alt: '' }));
  t.appendChild(Object.assign(document.createElement('span'), { textContent: msg })); t.style.opacity = '1';
  clearTimeout((t as any)._h); (t as any)._h = setTimeout(() => (t.style.opacity = '0'), 1800);
}

// ---- dialogue: speaker portrait + name plate + typed text
const speaker = (who: string) => STORY.extras?.[who] ? { name: STORY.extras[who].name, portrait: who } : who === 'detective' ? { name: 'THE DETECTIVE', portrait: 'fox' } : { name: STORY.characters[who]?.name ?? who.toUpperCase(), portrait: STORY.characters[who]?.portrait ?? who };
let typeRate = 1, typeWho = 'detective', voiced = false;
let dlgQueue: Line[] = [], dlgDone: (() => void) | null = null, typing = 0, full = '', shown = 0, lineNo = 0;
function say(lines: Line[], done?: () => void) {
  dlgQueue = lines.filter(l => l[2]); dlgDone = done ?? null; state.busy = true;
  for (const l of dlgQueue) Audio.preloadVoice(take(l[0], l[2]));   // the whole conversation's voices start loading now
  if (!dlgQueue.length) { const f = dlgDone; dlgDone = null; f ? f() : (state.busy = false); return; }
  $('choices').classList.add('hidden'); $('dlg').classList.remove('hidden'); nextLine();
}
function nextLine() {
  const l = dlgQueue.shift();
  if (!l) { Audio.stopVoice(); $('dlg').classList.add('hidden'); state.busy = false; const f = dlgDone; dlgDone = null; f?.(); return; }
  const sp = speaker(l[0]);
  ($('dlg').querySelector('.portrait img') as HTMLImageElement).src = `/portraits/portrait_${sp.portrait}_${l[1] || 'neutral'}.png`;
  $('dlg').querySelector('.plate')!.textContent = sp.name;
  noteUnlisted(l[0], l[2]);
  Menus.snapPixels($('dlg'));
  typeWho = l[0]; Audio.stopVoice(); const url = take(l[0], l[2]); voiced = !!url;
  full = l[2]; shown = 0; $('dlg').querySelector('p')!.textContent = '';
  // the text types along with the voice: it waits for the recording to actually start (never longer than a moment)
  const line = ++lineNo, start = () => { if (line === lineNo && !typing && shown === 0) typing = 1; };
  typing = 0;
  if (url) { Audio.voice(url, undefined, start); setTimeout(start, 2000); } else start(); typeRate = ({ rowan: 0.85, alden: 0.8, walter: 0.9, clara: 1.15, edgar: 1.0 } as Record<string, number>)[l[0]] ?? 1.05;
  ($('dlg').querySelector('.next') as HTMLElement).style.visibility = 'hidden';
}
function tickType() {
  if (!typing) return;
  const before = shown;
  shown = Math.min(full.length, shown + [1, 1, 2, 3, 6][settings.textSpeed - 1]);
  if (!voiced && Math.floor(shown / 3) > Math.floor(before / 3) && /[A-Za-z0-9]/.test(full[shown - 1] ?? '')) Audio.blip(typeWho);   // blip voice unless the line is recorded
  $('dlg').querySelector('p')!.textContent = full.slice(0, shown);
  if (shown >= full.length) { typing = 0; ($('dlg').querySelector('.next') as HTMLElement).style.visibility = 'visible'; }
}
// Esc in a conversation opens the pause screen over it: the line in progress is shown in full and its voice stops;
// RESUME returns to the same conversation (the detective stays held while it is open)
function escDialogue() {
  if (!$('prologue').classList.contains('hidden') || !$('cover').classList.contains('hidden')) return;   // backstory / phone call: their own Esc
  Audio.stopVoice();
  if (typing || shown < full.length) { typing = 1; shown = full.length; tickType(); }
  state.busy = true; Menus.pause();
}
function advanceDialogue() {
  if (typing || shown < full.length) { typing = 1; shown = full.length; tickType(); return; }
  nextLine();
}

// ---- topic menu in the dialogue box: 6 per page (3 x 2), MORE pages through long menus
// voice audit: any line shown on screen that is missing from the voice sheet (so it could never get a recording)
const unlisted = new Set<string>(); let listed: Set<string> | null = null;
function noteUnlisted(who: string, text: string) { listed ??= new Set(allLines().map(l => l.id)); if (!listed.has(voiceId(who, text))) unlisted.add(`${who} | ${text}`); }
type Opt = { label: string; fn: () => void; asked?: boolean };
const menuPage: Record<string, number> = {};          // the page of topics last shown per speaker: after a reply the menu reopens there
function menu(who: string, opts: Opt[], page?: number) {
  state.busy = true;
  const d = $('dlg'); d.classList.remove('hidden');
  const sp = speaker(who);
  (d.querySelector('.portrait img') as HTMLImageElement).src = `/portraits/portrait_${sp.portrait}_neutral.png`;
  d.querySelector('.plate')!.textContent = sp.name; d.querySelector('p')!.textContent = '';
  (d.querySelector('.next') as HTMLElement).style.visibility = 'hidden';
  const per = 6, pages = Math.ceil(opts.length / (per - 1));
  page = opts.length <= per ? 0 : Math.min(page ?? menuPage[who] ?? 0, pages - 1); menuPage[who] = page;
  const slice = opts.length <= per ? opts : opts.slice(page * (per - 1), page * (per - 1) + per - 1);
  const shownOpts: Opt[] = opts.length <= per ? slice : [...slice, { label: 'MORE ›', fn: () => menu(who, opts, (page + 1) % pages) }];
  const box = $('choices'); box.classList.remove('hidden');
  box.innerHTML = shownOpts.map((o, i) => `<button class="choice${o.asked ? ' asked' : ''}" data-i="${i}">${o.label}</button>`).join('');
  box.querySelectorAll('button').forEach(b => (b as HTMLButtonElement).onclick = () => { box.classList.add('hidden'); shownOpts[+(b as HTMLElement).dataset.i!].fn(); });
  // no choice looks selected until the keyboard is used: arrows / Tab reveal the cursor, E / Enter / Space then pick it
  box.classList.remove('nav');
  const btns = Array.from(box.querySelectorAll('button')) as HTMLButtonElement[];
  btns[0].focus({ preventScroll: true });
  Menus.snapPixels($('dlg'));
  box.onkeydown = e => {
    const i = Math.max(0, btns.indexOf(document.activeElement as HTMLButtonElement)), cols = 3;
    const step: Record<string, number> = { ArrowRight: 1, ArrowLeft: -1, ArrowDown: cols, ArrowUp: -cols, d: 1, a: -1, s: cols, w: -cols };
    const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if (k in step || k === 'Tab') {
      e.preventDefault();
      if (box.classList.contains('nav')) btns[(i + (k === 'Tab' ? (e.shiftKey ? -1 : 1) : step[k]) + btns.length) % btns.length].focus();
      box.classList.add('nav'); return;
    }
    if (k === 'Enter' || k === ' ' || k === 'e') {
      e.preventDefault(); e.stopPropagation();
      if (box.classList.contains('nav')) btns[i].click(); else box.classList.add('nav');
    }
  };
}
function report(fx: { granted: string[]; recorded: string[] }) {
  for (const k of fx.granted) toast('EVIDENCE ADDED: ' + EVIDENCE[k].title.toUpperCase(), '/' + EVIDENCE[k].icon);
  if (fx.granted.length) Audio.sfx('evidence', { vol: 0.8 });
  if (fx.recorded.length && !fx.granted.length) { toast('STATEMENT RECORDED', '/ui/ui_icon_speech.png'); Audio.sfx('statement', { vol: 0.7 }); }
}
const endTalk = () => { Audio.stopVoice(); $('dlg').classList.add('hidden'); $('choices').classList.add('hidden'); state.busy = false; };

// ---- suspects: greeting, topics, present evidence, leave (Production Script 11-15)
const asked = new Set<string>();
function talk(who: string) {
  if (STORY.extras?.[who]) return say([[who, 'neutral', STORY.extras[who].line]]);   // background people: a single line
  menuPage[who] = 0;
  if (who !== 'rowan' && !S.flags.has('met_' + who)) { S.flags.add('met_' + who); toast('SUSPECT ADDED: ' + speaker(who).name.toUpperCase(), `/portraits/avatar_${who}.png`); }   // first meeting: the suspect joins the notebook's Suspects page;   // the Suspects page shows who has been spoken to                                   // a new conversation starts on the first page
  if (who === 'rowan') return rowan();
  const c = STORY.characters[who];
  const guarded = c.guardFlag && S.flags.has(c.guardFlag);
  const greet = guarded ? STORY.universal.guardedGreeting : (S.flags.has('deathFound') && c.greetingDeath) || c.greeting;
  say([[who, guarded ? 'concerned' : 'neutral', greet]], () => topics(who));
}
function topics(who: string) {
  const c = STORY.characters[who];
  const opts: Opt[] = (c.topics as any[]).filter(t => cond(t.if)).map(t => ({
    label: t.q, asked: asked.has(who + t.q),
    fn: () => {
      asked.add(who + t.q);
      const lines: Line[] = []; if (t.line) lines.push(['detective', 'neutral', t.line]);
      if (t.say) lines.push([who, 'neutral', t.say]);
      say(lines, () => { report(apply(t.do, who, t.say)); topics(who); });
    },
  }));
  if (presentable().length) opts.push({ label: STORY.universal.present, fn: () => present(who) });
  opts.push({ label: STORY.universal.leave, fn: () => say([[who, 'neutral', c.leave]], endTalk) });
  menu(who, opts);
}
function present(who: string) {
  const c = STORY.characters[who];
  pick(id => {
    if (!id) return topics(who);
    const guarded = c.guardFlag && S.flags.has(c.guardFlag);
    const rule = (c.present as any[]).find(r => r.items.includes(id) && cond(r.if));
    if (rule && guarded && !(c.guardAllow ?? []).includes(id)) return say([[who, 'concerned', STORY.universal.guardedGreeting]], () => topics(who));
    if (!rule) return say([[who, 'neutral', c.fallback]], () => topics(who));
    say([[who, 'neutral', rule.say]], () => { report(apply(rule.do, who, rule.say)); topics(who); });
  });
}
// evidence picker: discovered items + recorded W2 only (script 15)
function pick(done: (id: string | null) => void) {
  const m = $('present'), grid = m.querySelector('.grid')!;
  grid.innerHTML = presentable().map(p => `<button class="pitem" data-id="${p.id}"><img src="${p.icon}" alt=""><span>${p.label}</span></button>`).join('');
  m.classList.remove('hidden'); $('dlg').classList.add('hidden');
  const close = (id: string | null) => { m.classList.add('hidden'); done(id); };
  grid.querySelectorAll('button').forEach(b => (b as HTMLButtonElement).onclick = () => close((b as HTMLElement).dataset.id!));
  ($('bPresentCancel') as HTMLButtonElement).onclick = () => close(null);
  (grid.querySelector('button') as HTMLButtonElement | null)?.focus();
}

// ---- Rowan: briefing (S02), then requests (16)
function rowan() {
  const r = STORY.characters.rowan;
  if (S.phase === 'briefing') {
    const opts: Opt[] = ROWAN.menu.map(c => ({ label: c.q, asked: asked.has('rowan' + c.q), fn: () => { asked.add('rowan' + c.q); say(c.answer.map(l => [l.who, l.mood, l.text] as Line), rowan); } }));
    opts.push({ label: r.begin, fn: () => {
      endTalk(); S.phase = 'investigation';
      if (!state.tutorial) { state.tutorial = true; say(ROWAN.tutorial.map(l => [l.who, l.mood, l.text] as Line)); }
    } });
    return menu('rowan', opts);
  }
  say([['rowan', 'neutral', r.greeting]], () => requests());
}
function requests() {
  const r = STORY.characters.rowan;
  const opts: Opt[] = (r.requests as any[]).map(q => ({
    label: q.q, fn: () => {
      if (!cond(q.need)) return say([['rowan', 'concerned', q.else ?? r.missing]], requests);
      const escort = (q.do ?? []).includes('set:annexAuthorized') && !S.flags.has('deathFound');
      const interview = !!q.then && !S.flags.has('rowanInLibrary');   // "We'll speak with him together": the interview happens in the library
      if (interview) return say([['rowan', 'neutral', q.say]], () => {
        endTalk(); S.flags.add('rowanEscort'); S.flags.add('toLibrary'); scene?.startEscort(); scene?.walkToNext();
      });
      say([['rowan', 'neutral', q.say], ...((q.then ?? []) as Line[])], () => {
        report(apply(q.do, 'rowan', q.say));
        if (!escort) return requests();
        endTalk(); S.flags.add('rowanEscort'); scene?.startEscort(); scene?.walkToNext();   // "I'll accompany you": the two of them walk there together
      });
    },
  }));
  const death = S.flags.has('deathFound');
  opts.push({ label: r.next.q, fn: () => say([['rowan', 'think', death ? r.next.after : r.next.before]], requests) });
  if (death) opts.push({ label: 'Final theory', fn: () => { endTalk(); openTheory(); } });
  opts.push({ label: STORY.universal.leave, fn: endTalk });
  menu('rowan', opts);
}

// ---- Blackwater backstory (BW01-BW08), once per case, before the call. Scenes drawn in the stone frame,
// narration in the game's dialogue box (moved into the frame while it plays); SKIP or Esc ends it.
const CUES: Record<string, Record<number, 'swish' | 'land'>> = {
  BW07: { 12: 'swish', 17: 'land', 30: 'swish', 35: 'land', 48: 'swish', 53: 'land', 66: 'swish', 71: 'land' },   // measured from the fx sheet
};
function prologue(done: () => void) {
  const P = STORY.prologue.scenes as { id: string; title: string; ambient?: string; lines: Line[] }[];
  // cover the screen in the same moment the menu closes, so the room behind never flashes through
  const pbox = $('prologue'), pcv = pbox.querySelector('canvas') as HTMLCanvasElement, pg = pcv.getContext('2d')!;
  pg.fillStyle = '#0d0a10'; pg.fillRect(0, 0, pcv.width, pcv.height); (pbox.querySelector('.pribbon') as HTMLElement).textContent = '';
  // size the frame before it can be seen (its CSS scale comes from --pc), and keep it hidden until a scene is drawn
  const fitP = () => document.documentElement.style.setProperty('--pc', String(Math.max(1, Math.floor(Math.min((innerWidth - 24) / 512, (innerHeight - 24) / 302) * 4) / 4)));
  fitP(); pbox.classList.add('loading');
  pbox.classList.remove('hidden'); state.busy = true;
  if (!(prologue as any).ready) {                     // first time: load the eight scenes with the loading bar
    const ids = P.flatMap(s => s.ambient ? [s.id, s.ambient] : [s.id]);
    Loading.show('LOADING THE BACKSTORY', 'blackwater');
    const pics = ids.flatMap(id => [`/cinematics/prologue/${id}/base.png`, `/cinematics/prologue/${id}/fx_sheet.png`]);
    const voices = [...new Set(P.flatMap(s => s.lines.map(l => take(l[0], l[2])).filter(Boolean) as string[]))];   // its narration loads with it
    let picP = 0, vDone = 0; const step = () => Loading.set((picP * pics.length + vDone) / (pics.length + voices.length));
    return Promise.all([Loading.images(pics, p => { picP = p; step(); }), ...voices.map(u => Audio.voiceReady(u).then(() => { vDone++; step(); }))])
      .then(() => { (prologue as any).ready = true; Loading.hide(); setTimeout(() => prologue(done), 360); });
  }
  const box = $('prologue'), frame = box.querySelector('.pframe') as HTMLElement, cv = box.querySelector('canvas') as HTMLCanvasElement;
  const g = cv.getContext('2d')!; g.imageSmoothingEnabled = false;
  const res: Record<string, { b: HTMLImageElement; f: HTMLImageElement; a: any }> = {};
  const get = (id: string) => res[id] ??= (() => {
    const r = { b: new Image(), f: new Image(), a: null as any };
    r.b.src = `/cinematics/prologue/${id}/base.png`; r.f.src = `/cinematics/prologue/${id}/fx_sheet.png`;
    fetch(`/cinematics/prologue/${id}/anim.json`).then(x => x.json()).then(a => (r.a = a));
    return r;
  })();
  for (const s of P) { get(s.id); if (s.ambient) get(s.ambient); }
  addEventListener('resize', fitP);
  let cur = P[0].id, f = 0, live = true;
  const tick = setInterval(() => {                     // 12 fps: base once, effect frame over it
    const r = res[cur]; if (!r?.b.complete || !r.a) return;
    g.drawImage(r.b, 0, 0); box.classList.remove('loading');   // first drawn frame: show the frame
    const a = r.a, n = a.frames, k = settings.reducedMotion ? 0 : a.loop ? f % n : Math.min(f, n - 1);
    if (r.f.complete) g.drawImage(r.f, (k % a.columns) * 480, Math.floor(k / a.columns) * 270, 480, 270, 0, 0, 480, 270);
    const s = P.find(x => x.id === cur); if (s?.ambient && !a.loop && f >= n) { cur = s.ambient; f = 0; return; }
    // frame-locked sound cues: BW07's four newspapers slide onto the desk (swish as each starts, soft landing as it settles)
    const cue = CUES[cur]?.[f];
    if (cue === 'swish') Audio.pick('page', 4, { vol: 0.55, rate: 0.85 });
    else if (cue === 'land') Audio.pick('paper_land', 3, { vol: 0.35, rate: 1.15 });
    f++;
  }, 1000 / 12);
  const dlg = $('dlg'); frame.appendChild(dlg);
  Audio.music('backstory');
  state.busy = true; box.classList.remove('hidden');
  const end = () => {
    if (!live) return; live = false;
    clearInterval(tick); removeEventListener('keydown', key, true); removeEventListener('resize', fitP);
    dlgQueue = []; dlgDone = null; typing = 0; dlg.classList.add('hidden'); $('ui').appendChild(dlg);
    box.classList.add('hidden'); S.flags.add('prologueSeen'); done();
  };
  const key = (e: KeyboardEvent) => { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); end(); } };
  addEventListener('keydown', key, true);
  (box.querySelector('.pskip') as HTMLButtonElement).onclick = end;
  const play = (i: number) => {
    if (!live) return;
    const s = P[i]; cur = s.id; f = 0; (box.querySelector('.pribbon') as HTMLElement).textContent = s.title.toUpperCase();
    // sound follows what each scene shows: rain level, and thunder [delay ms, volume] for the storm
    const SND: Record<string, { rain: number; thunder?: [number, number][] }> = {
      BW01: { rain: 0 }, BW02: { rain: 0.24, thunder: [[2200, 0.35]] }, BW03: { rain: 0.6, thunder: [[700, 0.85], [5200, 0.6]] },
      BW04: { rain: 0.58, thunder: [[3000, 0.55]] }, BW05: { rain: 0.55, thunder: [[2600, 0.5]] }, BW06: { rain: 0.12 }, BW07: { rain: 0 }, BW08_entrance: { rain: 0.16 },
    };
    const snd = SND[s.id] ?? { rain: 0 };
    Audio.ambience('rain', snd.rain);
    for (const [ms, vol] of snd.thunder ?? []) setTimeout(() => { if (live && cur.startsWith(s.id)) Audio.sfx('/audio/ambience/thunder.ogg', { vol, rate: 0.9 + Math.random() * 0.2, spread: 0, bus: 'amb' }); }, ms);
    cv.classList.remove('fade');
    say(s.lines, () => {
      if (!live) return;
      if (i + 1 >= P.length) return end();
      cv.classList.add('fade'); setTimeout(() => play(i + 1), 380);
    });
  };
  play(0);
}

// ---- opening (S01): Rowan's call, then the university
function opening() {
  if (!S.flags.has('prologueSeen')) return prologue(opening);
  $('cover').classList.remove('hidden'); state.busy = true;
  Audio.music('investigation'); Audio.ambience('rain', 0.45);
  const o = STORY.opening, done = new Set<string>();
  const ask = () => {
    const opts: Opt[] = (o.answers as any[]).filter(a => !done.has(a.q)).map(a => ({
      label: a.q, fn: () => { const first = !done.size; done.add(a.q); say([...(a.say as Line[]), ...(first ? o.continuation as Line[] : [])], ask); },
    }));
    if (done.size) opts.push({ label: o.go, fn: () => { endTalk(); $('cover').classList.add('hidden'); S.phase = 'briefing'; travel('corridor_and_entrance', null); } });
    menu('rowan', opts);
  };
  ask();
}

// ---- evidence inspection
function inspect(id: string, more: string[] = []) {
  const e = EVIDENCE[id]; state.busy = true;
  const m = $('inspect');
  const art = m.querySelector('.art') as HTMLImageElement; art.src = '/' + (e.art ?? e.icon); art.classList.toggle('hi', !!e.art);
  m.querySelector('h2')!.textContent = e.title.toUpperCase();
  m.querySelector('.sum')!.textContent = e.id ? `Evidence ${e.id}` : '';
  m.querySelector('.slot')!.textContent = e.body + (e.note ? `\n\n${e.note}` : '');   // exact script text
  const add = $('bAdd') as HTMLButtonElement;
  add.textContent = S.evidence.has(id) ? 'IN NOTEBOOK' : 'ADD TO NOTEBOOK';
  add.disabled = S.evidence.has(id);
  add.onclick = () => { S.evidence.add(id); add.textContent = 'IN NOTEBOOK'; add.disabled = true; Audio.sfx('evidence', { vol: 0.8 }); toast('EVIDENCE ADDED: ' + e.title.toUpperCase(), '/' + e.icon); };
  ($('bClose') as HTMLButtonElement).textContent = more.length ? 'NEXT' : 'CLOSE';
  ($('bClose') as HTMLButtonElement).onclick = () => { closeInspect(); if (more.length) inspect(more[0], more.slice(1)); };
  m.classList.remove('hidden'); add.focus();
  const rec = RECORDED[id] && take(RECORDED[id], recorderWords(e));   // the recorder plays its message
  if (rec) setTimeout(() => { if (!m.classList.contains('hidden')) Audio.voice(rec); }, 250);
}
const closeInspect = () => { $('inspect').classList.add('hidden'); Audio.stopVoice(); state.busy = false; };

// ---- notebook: kit index tabs (evidence / statements); entries flow across both pages and turn with the page-turn animation
let nbSection: 'ev' | 'st' | 'su' = 'ev';
function fillNotebook(section: 'ev' | 'st' | 'su', turnIn = false) {
  nbSection = section;
  const book = $('notebook').querySelector('.book') as HTMLElement, flow = book.querySelector('.flow') as HTMLElement;
  const tabs = book.querySelector('.nbtabs') as HTMLElement;
  tabs.innerHTML = '';
  for (const [k, label] of [['ev', 'Evidence'], ['st', 'Statements'], ['su', 'Suspects']] as const) {
    const t = document.createElement('button'); t.className = `nbtab ${k}${k === section ? ' on' : ''}`; t.title = label; t.setAttribute('aria-label', label);
    t.onclick = () => { if (k !== nbSection && !book.classList.contains('turning')) turnPage(book, 1, settings.reducedMotion, () => fillNotebook(k)); };
    tabs.appendChild(t);
  }
  if (section === 'ev') {
    const ev = Object.keys(EVIDENCE).filter(k => S.evidence.has(k)).sort((a, b) => EVIDENCE[a].id.localeCompare(EVIDENCE[b].id));
    flow.innerHTML = '<h3>EVIDENCE</h3><ul>' + (ev.map(id => `<li class="ev" tabindex="0" data-id="${id}" title="Open"><img src="/${EVIDENCE[id].icon}" alt=""><span><b>${EVIDENCE[id].id} · ${EVIDENCE[id].title}</b><span class="t">${EVIDENCE[id].body}</span></span></li>`).join('')
      || '<li class="empty"><img src="/evidence/ev_folder.png" alt=""><span>No evidence collected yet.</span></li>') + '</ul>';
    flow.querySelectorAll('li.ev').forEach(li => {
      const open = () => { closeNotebook(); inspect((li as HTMLElement).dataset.id!); };
      (li as HTMLElement).onclick = open;
      (li as HTMLElement).onkeydown = e => { if (e.key === 'Enter') open(); };
    });
  } else if (section === 'su') {                    // suspects: each appears only once the detective has spoken to them, in the order they were met
    const SUSPECTS = ['alden', 'walter', 'clara', 'edgar'];
    const met = [...S.flags].filter(f => f.startsWith('met_')).map(f => f.slice(4)).filter(w => SUSPECTS.includes(w));   // flags keep the order they were added (and are saved in that order)
    const where = (who: string) => Object.values(STORY.rooms as Record<string, any>).find(r => (r.npcs ?? []).some((n: any) => n.who === who))?.name ?? '';
    flow.innerHTML = '<h3>SUSPECTS</h3><ul>' + (met.map(who => {
      const sp = speaker(who), n = [...S.statements.values()].filter(st => st.who === who).length;
      return `<li class="su"><img src="/portraits/portrait_${sp.portrait}_neutral.png" alt=""><span><b>${sp.name}</b><span class="t">${where(who)}</span>`
        + `<span class="t">${n} ${n === 1 ? 'statement' : 'statements'} recorded</span></span></li>`;
    }).join('') || '<li class="empty"><img src="/ui/ui_icon_magnifier.png" style="width:3.7cqw" alt=""><span>No one questioned yet.</span></li>') + '</ul>';
  } else {                                          // statements grouped by who said them
    const by = new Map<string, [string, string][]>();
    for (const [id, st] of S.statements) by.set(st.who, [...(by.get(st.who) ?? []), [id, st.text]]);
    flow.innerHTML = '<h3>STATEMENTS</h3>' + ([...by].map(([who, list]) => `<h4>${speaker(who).name}</h4><ul>${list.map(([id, t]) => `<li class="st"><span><b>${id}</b><span class="t">${t}</span></span></li>`).join('')}</ul>`).join('')
      || '<ul><li class="empty"><img src="/ui/ui_icon_speech.png" style="width:3.7cqw" alt=""><span>No statements recorded yet.</span></li></ul>');
  }
  layNotebook(0);
}
let nbAt = 0, nbPages = 1;
function layNotebook(at: number) {
  const book = $('notebook').querySelector('.book') as HTMLElement, spread = book.querySelector('.spread') as HTMLElement, flow = book.querySelector('.flow') as HTMLElement;
  const cs = getComputedStyle(flow), pageW = parseFloat(cs.columnWidth) || 1, gap = parseFloat(cs.columnGap) || 0;   // page sizes come from CSS (cqw), so they always match the book
  const cols = Math.max(1, Math.round((flow.scrollWidth + gap) / (pageW + gap)));
  nbPages = Math.max(1, Math.ceil(cols / 2)); nbAt = Math.max(0, Math.min(at, nbPages - 1));
  flow.scrollLeft = nbAt * (spread.clientWidth + gap);
  book.querySelector('.nbturn.prev')!.classList.toggle('off', nbAt === 0);
  book.querySelector('.nbturn.next')!.classList.toggle('off', nbAt >= nbPages - 1);
  book.querySelector('.nbcount')!.textContent = nbPages > 1 ? `${nbAt + 1} / ${nbPages}` : '';
}
function openNotebook() {
  if (state.busy) return;
  state.busy = true;
  const book = $('notebook').querySelector('.book') as HTMLElement;
  $('notebook').classList.remove('hidden');
  fillNotebook(nbSection);
  (book.querySelector('.nbturn.prev') as HTMLButtonElement).onclick = () => { if (!book.classList.contains('turning')) turnPage(book, -1, settings.reducedMotion, () => layNotebook(nbAt - 1)); };
  (book.querySelector('.nbturn.next') as HTMLButtonElement).onclick = () => { if (!book.classList.contains('turning')) turnPage(book, 1, settings.reducedMotion, () => layNotebook(nbAt + 1)); };
  openBook(book, settings.reducedMotion, () => { layNotebook(nbAt); ($('bNbClose') as HTMLButtonElement).focus(); });
}
addEventListener('resize', () => { if (!$('notebook').classList.contains('hidden')) layNotebook(nbAt); });   // keep the page position right after a resize
// ---- touch controls: the d-pad holds a direction (slide between buttons to turn), E interacts / advances dialogue
const touchDir = { up: false, down: false, left: false, right: false };
const TOUCH = Q.has('touch') || matchMedia('(pointer: coarse)').matches;
{
  const pad = document.querySelector('#touch .tpad') as HTMLElement, act = document.querySelector('#touch .tact') as HTMLElement;
  const setDir = (d: string | null) => { for (const k of Object.keys(touchDir) as (keyof typeof touchDir)[]) touchDir[k] = k === d; pad.querySelectorAll('button').forEach(b => b.classList.toggle('on', (b as HTMLElement).dataset.dir === d)); };
  const at = (e: PointerEvent) => (document.elementFromPoint(e.clientX, e.clientY) as HTMLElement | null)?.closest('[data-dir]')?.getAttribute('data-dir') ?? null;
  pad.addEventListener('pointerdown', e => { e.preventDefault(); pad.setPointerCapture(e.pointerId); setDir(at(e)); });
  pad.addEventListener('pointermove', e => { if (pad.hasPointerCapture(e.pointerId)) setDir(at(e)); });
  for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) pad.addEventListener(ev, () => setDir(null));
  act.addEventListener('pointerdown', e => { e.preventDefault(); act.classList.add('on'); scene?.interact(); });
  for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) act.addEventListener(ev, () => act.classList.remove('on'));
  setInterval(() => {                                // shown on touch screens, only while the player can walk
    const show = TOUCH && !!scene && !state.busy && !Menus.isOpen() && $('dlg').classList.contains('hidden');
    $('touch').classList.toggle('hidden', !show); if (!show) setDir(null);
  }, 150);
}
const closeNotebook = () => { $('notebook').classList.add('hidden'); state.busy = false; };
const shutNotebook = () => closeBook($('notebook').querySelector('.book') as HTMLElement, settings.reducedMotion, closeNotebook);

$('dlg').addEventListener('click', e => {
  if (!$('choices').classList.contains('hidden') || (e.target as HTMLElement).closest('#choices')) return;
  advanceDialogue();
});
$('bNbClose').onclick = shutNotebook;
$('bNotebook').onclick = openNotebook;

// ------------------------------------------------------------------ final theory (17) and endings (18)
const theoryAvailable = () => S.flags.has('deathFound') && S.phase !== 'finalized';
function openTheory() {
  if (!theoryAvailable()) return toast('AVAILABLE AFTER THE BODY IS FOUND', '/ui/ui_icon_padlock.png');
  state.busy = true;
  const T = STORY.theory, seed = Date.now() % 100000;
  const t: Theory = { answers: {}, cites: {} };
  const steps = [...T.questions.map((q: any) => ({ kind: 'q', q })), ...T.claims.map((c: any) => ({ kind: 'c', c })), { kind: 'review' }];
  const back = () => { Menus.close(); state.busy = false; };
  const show = (i: number) => {
    const s: any = steps[i], head = Menus.el('p', 'mnote', `FINAL THEORY · ${Math.min(i + 1, steps.length - 1)} / ${steps.length - 1}`);
    const nav = Menus.el('div', 'mbtns');
    if (i > 0) nav.appendChild(Menus.btn('BACK', 'wide', () => show(i - 1), { icon: 'back' }));
    if (s.kind === 'q') {
      const opts = Menus.el('div', 'mtopts');
      for (const o of shuffled(s.q.options as string[], seed + i)) {
        const b = Menus.btn(o.charAt(0).toUpperCase() + o.slice(1), 'parchment' + (t.answers[s.q.id] === o ? ' on' : ''), () => { t.answers[s.q.id] = o; show(i + 1); });
        opts.appendChild(b);
      }
      return Menus.sheet('mtheory', [head, Menus.el('h2', 'mtitle', s.q.q), opts, nav], back);
    }
    if (s.kind === 'c') {
      const chosen = new Set(t.cites[s.c.id] ?? []);
      const grid = Menus.el('div', 'mtcites');
      const next = Menus.btn('NEXT', 'wide', () => { t.cites[s.c.id] = [...chosen]; show(i + 1); }, { icon: 'forward', disabled: !s.c.optional && !chosen.size });
      for (const p of presentable().filter(p => p.key)) {
        const b = Menus.el('button', 'pitem' + (chosen.has(p.id) ? ' on' : ''), `<img src="${p.icon}" alt=""><span>${p.label}</span>`) as HTMLButtonElement;
        b.onclick = () => { chosen.has(p.id) ? chosen.delete(p.id) : chosen.add(p.id); b.classList.toggle('on'); next.disabled = !s.c.optional && !chosen.size; };
        grid.appendChild(b);
      }
      nav.appendChild(next);
      return Menus.sheet('mtheory', [head, Menus.el('h2', 'mtitle', 'Cite evidence: ' + s.c.label), grid, nav], back);
    }
    const sum = Menus.el('div', 'mtsum');
    for (const q of T.questions) sum.appendChild(Menus.el('p', '', `<b>${q.q}</b> ${t.answers[q.id] ?? '—'}`));
    for (const c of T.claims) sum.appendChild(Menus.el('p', '', `<b>${c.label}:</b> ${(t.cites[c.id] ?? []).join(', ') || '—'}`));
    nav.appendChild(Menus.btn('SUBMIT', 'destructive', () => Menus.dialog(Menus.DLG.finalTheory(() => finish(judge(t)), () => show(i))), { icon: 'tick', disabled: T.questions.some((q: any) => !t.answers[q.id]) }));
    Menus.sheet('mtheory', [Menus.el('h2', 'mtitle', 'FINAL THEORY'), sum, nav], back);
  };
  show(0);
}
function finish(e: 'A' | 'B' | 'C') {
  S.phase = 'finalized'; S.ending = e; Menus.autosave();
  Audio.music(e === 'A' ? 'tension' : 'ending');
  Menus.close();
  const E = STORY.endings;
  const lines: Line[] = e === 'A' ? E.A.lines : [...E.B.lines, ...(e === 'C' ? E.C.extra : []), ...(E.epilogue as any[]).filter(x => cond(x.if)).map(x => x.line)];
  say(lines, endCard);
}
function endCard() {
  state.busy = true;
  const E = STORY.endings, e = (S.ending || 'A') as 'A' | 'B' | 'C', end = E[e];
  const suspects = ['alden', 'walter', 'clara', 'edgar'];
  Menus.endScreen({
    ending: e, title: end.title, text: end.text,
    stats: { evidence: S.evidence.size, evidenceTotal: Object.keys(EVIDENCE).length, statements: S.statements.size, suspects: suspects.filter(w => S.flags.has('met_' + w)).length, suspectsTotal: suspects.length },
    restart: () => Menus.dialog(Menus.DLG.restart(() => { resetCase(); Menus.close(); state.busy = false; begin(); }, endCard)),
    reveal: () => Menus.dialog(Menus.DLG.reveal(() => Menus.solution(E.solution, endCard), endCard)),
    toTitle: () => Menus.startMenu(),
  });
}

// ------------------------------------------------------------------ geometry
const inPoly = (x: number, y: number, p: [number, number][]) => {
  let c = false;
  for (let i = 0, j = p.length - 1; i < p.length; j = i++)
    if ((p[i][1] > y) !== (p[j][1] > y) && x < ((p[j][0] - p[i][0]) * (y - p[i][1])) / (p[j][1] - p[i][1]) + p[i][0]) c = !c;
  return c;
};
const inReach = (x: number, y: number, r: Rect) => x >= r[0] - 50 && x <= r[0] + r[2] + 50 && y >= r[1] && y <= r[1] + r[3] + 110;
const inRect = (x: number, y: number, r: Rect, pad = 0) => x >= r[0] - pad && x <= r[0] + r[2] + pad && y >= r[1] - pad && y <= r[1] + r[3] + pad;

let scene: Room | null = null;

// change room in-page: state is kept, the scene restarts with the new room
// Rowan walks with the detective ('rowanEscort'): to the annex after "Search the annex", to the library after "Interview Alden"
// ('toLibrary'). The two walk the route by themselves, room by room.
const ROWAN_ANNEX: [number, number] = [300, 308];   // where Rowan stands in the annex after the discovery
const ROWAN_LIBRARY: [number, number] = [426, 268];   // ...and in the library, beside Alden, after the interview (rest of the case)
const ROUTE: Record<string, Record<string, string>> = {
  old_records_annex: { corridor_and_entrance: 'restricted_archive', restricted_archive: 'old_records_annex' },
  library___main_hall: { old_records_annex: 'restricted_archive', restricted_archive: 'corridor_and_entrance', corridor_and_entrance: 'library___main_hall', security_room: 'corridor_and_entrance', archivists_office: 'corridor_and_entrance' },
};
const escortGoal = () => (S.flags.has('toLibrary') ? 'library___main_hall' : 'old_records_annex');
const nextRoom = () => ROUTE[escortGoal()][ROOM];
// where the two stop in front of each door (room>next): just inside the doorway
const DOOR_STOP: Record<string, [number, number]> = {
  'corridor_and_entrance>restricted_archive': [520, 198], 'restricted_archive>old_records_annex': [375, 200],
  'old_records_annex>restricted_archive': [375, 312], 'restricted_archive>corridor_and_entrance': [360, 254],
  'corridor_and_entrance>library___main_hall': [450, 304], 'security_room>corridor_and_entrance': [600, 214], 'archivists_office>corridor_and_entrance': [700, 220],
};
let rowanInAnnex = false;                              // after the discovery he stays in the annex until the detective leaves it
function travel(to: string, fromName: string | null) {
  if (ROOM === 'old_records_annex' && to !== ROOM) rowanInAnnex = false;
  ROOM = to; S.room = to; ARRIVE = fromName;
  state.fox = null;
  if (scene) scene.scene.restart();
}

// ------------------------------------------------------------------ scene
class Room extends Phaser.Scene {
  room!: RoomData; fox!: Phaser.GameObjects.Sprite; foxShadow!: Phaser.GameObjects.Ellipse;
  keys!: Record<string, Phaser.Input.Keyboard.Key>; facing = 'left'; chars: Record<string, CharData> = {};
  near: { kind: string; idx: number; label: string; x: number; y: number; who?: string; lx?: number; rx?: number } | null = null;
  npcs: { who: string; x: number; y: number }[] = [];
  extras: { x: number; y: number }[] = [];
  spawn: [number, number] = [600, 246];
  lastPos: [number, number] | null = null;
  occ: { o: { rect: Rect; depth: number }; img: Phaser.GameObjects.Image }[] = [];
  condProps: { p: NonNullable<RoomData['props']>[number]; img: Phaser.GameObjects.Image }[] = [];
  doorPad?: number[];                                  // per-door trigger reach, measured when the room is built
  hots: Hot[] = [];
  stride = 0;
  follower?: { s: Phaser.GameObjects.Sprite; sh: Phaser.GameObjects.Ellipse; n: { who: string; x: number; y: number; follow?: boolean }; trail: [number, number][]; face: string; walking?: boolean; turn?: number; goal?: boolean };
  pair = false;                                        // the annex walk: both walk to the door by themselves
  lives: { who: string; s: Phaser.GameObjects.Sprite; sh: Phaser.GameObjects.Ellipse; n: { who: string; x: number; y: number }; face: string; base: string;
    steps?: LifeStep[]; i: number; t: number; glance: number; walking: boolean }[] = [];

  constructor() { super('room'); }

  preload() {
    const t0 = performance.now();
    this.load.on('progress', (p: number) => {
      if (bootRoom < 1) { bootRoom = p * 0.5; return bootTick(); }
      if (!Loading.isShown() && performance.now() - t0 > 150) { Loading.show('ENTERING ' + (roomInfo().name ?? '').toUpperCase()); document.getElementById('loading')!.classList.add('ingame'); }
      Loading.set(p * 0.5);
    });
    this.load.once('loaderror', (f: { key: string }) => { console.error('failed to load', f.key); Menus.stateScreen('broken'); });   // a case file is missing: the jammed projector
    this.load.json(`room:${ROOM}`, `/rooms/${ROOM}/room.json?v=${Date.now()}`);   // never serve stale room data
    if (!this.textures.exists(`bg:${ROOM}`)) this.load.image(`bg:${ROOM}`, `/rooms/${ROOM}/background.png`);
    for (const c of ROSTER) if (!this.cache.json.exists(c)) this.load.json(c, `/characters/${c}/${c}.json`);
  }

  create() {
    this.fox = undefined as any;                                 // the previous room's sprite was destroyed with the old scene
    this.room = this.cache.json.get(`room:${ROOM}`);
    [W, H] = this.room.size ?? [744, 272];
    for (const c of ROSTER) this.chars[c] = this.cache.json.get(c);
    for (const [c, d] of Object.entries(this.chars))
      for (const [name, a] of Object.entries(d.animations))
        if (!this.textures.exists(`${c}:${name}`)) this.load.spritesheet(`${c}:${name}`, `/characters/${c}/${a.file}`, { frameWidth: a.frameWidth, frameHeight: a.frameHeight });
    for (const p of this.room.props ?? []) if (!this.textures.exists(`prop:${ROOM}:${p.name}`)) this.load.image(`prop:${ROOM}:${p.name}`, `/rooms/${ROOM}/${p.file}`);
    this.load.on('progress', (p: number) => { if (bootRoom < 1) { bootRoom = 0.5 + p * 0.5; bootTick(); } else Loading.set(0.5 + p * 0.5); });
    this.load.once('complete', () => { this.load.off('progress'); if (bootRoom < 1) { bootRoom = 1; bootTick(); } else if (Loading.isShown()) Loading.hide(); this.build(); });
    this.load.start();
  }

  build() {
    scene = this; setRoomLabel();
    if (!Menus.isOpen()) Audio.ambience('rain', RAIN[ROOM] ?? 0.2); if (ARRIVE) setTimeout(() => Audio.sfx('door_close', { vol: 0.7 }), 250);
    if (!Menus.isOpen() && S.phase !== 'opening' && S.phase !== 'finalized') storyMusic();
    const arrive = (STORY.doorLines.arrive as Record<string, Line>)[ROOM];        // first visit: one line from the detective
    if (ARRIVE && arrive && !S.flags.has('arrived_' + ROOM)) { S.flags.add('arrived_' + ROOM); this.time.delayedCall(650, () => { if (!state.busy) say([arrive]); }); }
    this.occ = []; this.npcs = []; this.extras = []; this.lastPos = null; this.doorPad = undefined;
    const bgKey = `bg:${ROOM}`;
    this.add.image(0, 0, bgKey).setOrigin(0).setScale(SCALE).setDepth(-1);
    this.occ = this.room.occluders.map(o => {
      const [x, y, w, h] = o.rect;
      return { o, img: this.add.image(0, 0, bgKey).setOrigin(0).setScale(SCALE).setCrop(x / SCALE, y / SCALE, w / SCALE, h / SCALE).setDepth(o.depth).setVisible(false) };
    });
    if (ROOM === 'archivists_office' && !settings.reducedMotion) this.lightning();
    if (!settings.reducedMotion) this.cameras.main.fadeIn(350, 16, 12, 18);   // room transition
    this.condProps = [];
    for (const p of this.room.props ?? []) {
      const img = this.add.image(p.x, p.y, `prop:${ROOM}:${p.name}`).setOrigin(0).setScale(SCALE).setDepth(p.depth);
      if (p.if) img.setVisible(cond(p.if));            // shown only once a story condition holds
      if (p.if || p.block || p.over) this.condProps.push({ p, img });   // block: solid floor (Elias's body)
    }
    for (const [c, d] of Object.entries(this.chars))
      for (const [name, a] of Object.entries(d.animations))
        if (!this.anims.exists(`${c}:${name}`)) this.anims.create({ key: `${c}:${name}`, frames: this.anims.generateFrameNumbers(`${c}:${name}`), frameRate: a.fps, repeat: -1 });

    // characters from the story data; Rowan leaves the lobby only for the one-shot annex scene
    const npcList = ((roomInfo().npcs ?? []) as { who: string; pos: [number, number]; face: string }[])
      .filter(n => n.who !== 'rowan' || (!S.flags.has('rowanEscort') && !rowanInAnnex && !S.flags.has('rowanInLibrary')));
    if (!S.flags.has('rowanEscort')) {
      if (ROOM === 'old_records_annex' && rowanInAnnex) npcList.push({ who: 'rowan', pos: ROWAN_ANNEX, face: 'left' });
      if (ROOM === 'library___main_hall' && S.flags.has('rowanInLibrary')) npcList.push({ who: 'rowan', pos: ROWAN_LIBRARY, face: 'left' });
    }
    this.lives = [];
    const person = (who: string, pos: [number, number], face: string) => {
      const sh = this.add.ellipse(pos[0], pos[1], 44, 12, 0x211c26, 0.38).setDepth(pos[1] - 1).setScale(CHAR / 2);
      const sp = this.actor(who, `idle_${face}`, pos[0], pos[1]);
      if (who === 'rowan') { sh.setName('rowan'); sp.setName('rowan'); }
      const n = { who, x: pos[0], y: pos[1] };
      this.npcs.push(n);
      this.lives.push({ who, s: sp, sh, n, face, base: face, steps: ROUTINES[who], i: 0, t: 0, glance: 4 + Math.random() * 6, walking: false });
    };
    for (const n of npcList) person(n.who, n.pos, n.face);
    for (const e of EXTRAS[ROOM] ?? []) person(e.who, e.pos, e.face);   // background people (talkable: one line each, story data: extras)
    this.hots = (roomInfo().hotspots ?? []) as Hot[];


    this.foxShadow = this.add.ellipse(0, 0, 44, 12, 0x211c26, 0.38);
    const sp = (ARRIVE && this.room.spawns[ARRIVE]) || Object.values(this.room.spawns)[0];
    const [sx, sy, sdir] = state.fox ? [...state.fox, 'down'] : (sp ?? [W / 2, H - 30, 'down']);
    this.spawn = [Number(sx), Number(sy)];
    if (!this.free(...this.spawn)) {
      let best: [number, number] | null = null, bd = 1e9;
      for (let yy = 0; yy < H; yy += 4) for (let xx = 0; xx < W; xx += 4)
        if (this.free(xx, yy)) { const dd = (xx - this.spawn[0]) ** 2 + (yy - this.spawn[1]) ** 2; if (dd < bd) { bd = dd; best = [xx, yy]; } }
      if (best) this.spawn = best;
    }
    this.facing = String(sdir);
    this.fox = this.actor('detective', `idle_${sdir}`, this.spawn[0], this.spawn[1]);
    this.follower = undefined;
    if (S.flags.has('rowanEscort')) { this.startEscort(); if (ROOM === 'library___main_hall' && S.flags.has('toLibrary')) this.time.delayedCall(400, () => this.interview()); else this.walkToNext(); }
    const cam = this.cameras.main;
    cam.setZoom(Math.max(1, VW / W, VH / H)).setBounds(0, 0, W, H).setRoundPixels(true).startFollow(this.fox, true, 0.12, 0.12);

    const kb = this.input.keyboard!;
    for (const ev of ['E', 'SPACE', 'ENTER', 'N', 'TAB', 'ESC']) kb.removeAllListeners('keydown-' + ev);   // the scene restarts per room: no duplicate handlers
    this.keys = kb.addKeys('UP,DOWN,LEFT,RIGHT,W,A,S,D,E,SPACE,ENTER,N,ESC,SHIFT') as any;
    kb.on('keydown-E', () => this.interact());
    kb.on('keydown-SPACE', () => this.interact());
    kb.on('keydown-ENTER', () => this.interact());
    const nb = () => (!$('notebook').classList.contains('hidden') ? shutNotebook() : openNotebook());
    kb.on('keydown-N', nb);
    kb.addCapture('TAB'); kb.on('keydown-TAB', () => { if (!Menus.isOpen()) nb(); });
    kb.on('keydown-ESC', () => {
      if (Menus.isOpen()) return;
      if (!$('present').classList.contains('hidden')) return ($('bPresentCancel') as HTMLButtonElement).click();
      const open = ['inspect', 'notebook'].some(id => !$(id).classList.contains('hidden'));
      if (open) { closeInspect(); if (!$('notebook').classList.contains('hidden')) shutNotebook(); }
      else if (!$('dlg').classList.contains('hidden')) escDialogue();   // in a conversation: pause over it
      else { state.busy = true; Menus.pause(); }
    });
    this.time.addEvent({ delay: 33, loop: true, callback: tickType });

    // one-shot annex scene (10 / S08): first entry after Rowan authorises it
    if (ROOM === 'old_records_annex' && S.flags.has('rowanEscort') && !S.flags.has('deathFound')) {
      const A = STORY.annexScene;
      Audio.music(null);
      this.time.delayedCall(450, () => say(A.before, () => {
        state.busy = true; cam.fadeOut(600, 0, 0, 0);
        cam.once('camerafadeoutcomplete', () => { S.flags.add('deathFound'); S.phase = 'death'; this.settleRowan(); cam.fadeIn(600, 0, 0, 0); Audio.music('tension'); say(A.after); });
      }));
    }
  }

  lightning() {
    const src = this.textures.get(`bg:${ROOM}`).getSourceImage() as HTMLImageElement;
    const BOX = [160, 0, 250, 50];
    const w = BOX[2] - BOX[0], h = BOX[3] - BOX[1];
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const g = c.getContext('2d')!; g.drawImage(src, -BOX[0], -BOX[1]);
    const px = g.getImageData(0, 0, w, h), glass: boolean[] = [];
    for (let i = 0; i < w * h; i++) {
      const [r, gg, b] = [px.data[i * 4], px.data[i * 4 + 1], px.data[i * 4 + 2]];
      glass[i] = b > r + 12 && b > 50 && r + gg + b < 360;
      if (glass[i]) { px.data[i * 4] = 150 + r * 0.5; px.data[i * 4 + 1] = 165 + gg * 0.5; px.data[i * 4 + 2] = 205 + b * 0.2; px.data[i * 4 + 3] = 255; }
      else px.data[i * 4 + 3] = 0;
    }
    g.putImageData(px, 0, 0);
    if (!this.textures.exists('flash')) this.textures.addCanvas('flash', c);
    const flash = this.add.image(BOX[0] * SCALE, BOX[1] * SCALE, 'flash').setOrigin(0).setScale(SCALE).setDepth(0).setAlpha(0);
    const bc = document.createElement('canvas'); bc.width = w; bc.height = h;
    if (this.textures.exists('bolt')) this.textures.remove('bolt');
    this.textures.addCanvas('bolt', bc);
    const bolt = this.add.image(BOX[0] * SCALE, BOX[1] * SCALE, 'bolt').setOrigin(0).setScale(SCALE).setDepth(0.1).setAlpha(0);
    const room = this.add.rectangle(0, 0, W, H, 0xc8d4ff).setOrigin(0).setDepth(9000).setAlpha(0).setBlendMode(Phaser.BlendModes.ADD);
    const drawBolt = () => {
      const bg2 = bc.getContext('2d')!; bg2.clearRect(0, 0, w, h);
      let x = 12 + Math.floor(Math.random() * (w - 24));
      for (let y = 0; y < h; y++) {
        x += Math.floor(Math.random() * 3) - 1;
        for (const [dx, col] of [[0, '#ffffff'], [1, '#bcc8ff']] as const)
          if (glass[y * w + x + dx]) { bg2.fillStyle = col; bg2.fillRect(x + dx, y, 1, 1); }
        if (Math.random() < 0.08) { let bx = x; for (let k = 0; k < 4; k++) { bx += Math.random() < 0.5 ? -1 : 1; if (glass[(y + k) * w + bx]) { bg2.fillStyle = '#bcc8ff'; bg2.fillRect(bx, y + k, 1, 1); } } }
      }
      (this.textures.get('bolt') as Phaser.Textures.CanvasTexture).refresh();
    };
    const strike = () => {
      const withBolt = Math.random() < 0.6;
      if (withBolt) drawBolt();
      const seq: [number, number, number][] = [[0.9, 0.12, 1], [0.15, 0, 0], [0.7, 0.08, 1], [0.35, 0.03, 0], [0, 0, 0]];
      seq.forEach(([a, ra, b], i) => this.time.delayedCall(i * 70, () => { flash.setAlpha(a); room.setAlpha(ra); bolt.setAlpha(withBolt ? b : 0); }));
      this.time.delayedCall(400 + Math.random() * 900, () => Audio.sfx('/audio/ambience/thunder.ogg', { vol: withBolt ? 0.75 : 0.45, rate: 0.9 + Math.random() * 0.2, spread: 0, bus: 'amb' }));   // thunder follows the flash
      this.time.delayedCall(6000 + Math.random() * 8000, strike);
    };
    this.time.delayedCall(2500, strike);
  }

  actor(c: string, anim: string, x: number, y: number) {
    const a = this.chars[c].animations[anim];
    const s = this.add.sprite(x, y, `${c}:${anim}`).setScale(CHAR)
      .setOrigin(a.footAnchor[0] / a.frameWidth, a.footAnchor[1] / a.frameHeight).setDepth(y);
    s.play(`${c}:${anim}`);
    return s;
  }

  // Rowan escort: he appears beside the detective and walks a few steps behind along the path the detective took
  startEscort() {
    if (!this.fox?.active || this.follower) return;
    const here = this.npcs.find(n => n.who === 'rowan');   // he was standing in this room: he sets off from his own spot
    this.npcs = this.npcs.filter(n => n.who !== 'rowan'); this.lives = this.lives.filter(l => l.who !== 'rowan');
    this.children.list.filter(o => o.name === 'rowan').forEach(o => o.destroy());
    const fx = this.fox.x, fy = this.fox.y;
    const tries: [number, number][] = [[fx - 46, fy + 2], [fx + 46, fy + 2], [fx - 36, fy + 16], [fx + 36, fy + 16], [fx, fy + 24]];
    const clear = (tx: number, ty: number) => this.free(tx, ty) && this.npcs.every(n => Math.hypot(n.x - tx, n.y - ty) > 64);   // not squeezed against someone else
    const [x, y] = here ? [here.x, here.y] : tries.find(([tx, ty]) => clear(tx, ty)) ?? tries.find(([tx, ty]) => this.free(tx, ty)) ?? [fx, fy];
    const s = this.actor('rowan', 'idle_down', x, y);
    const sh = this.add.ellipse(x, y, 44, 12, 0x211c26, 0.38).setDepth(y - 1).setScale(CHAR / 2);
    const n = { who: 'rowan', x, y, follow: true };
    this.npcs.push(n);
    this.follower = { s, sh, n, trail: [[fx, fy]], face: 'down' };
  }
  // Rowan walks at his own pace: he waits until the detective is a few steps ahead, sets off along the detective's path,
  // and stops once he has caught up. Standing, he looks toward the next door on the way to the annex.
  follow(dt: number) {
    const f = this.follower; if (!f || !f.s.active) return;
    if (this.pair || state.busy) { f.s.setDepth(f.s.y).setScale(CHAR * this.depth(f.s.y)); f.sh.setPosition(f.s.x, f.s.y).setDepth(f.s.y - 1); f.n.x = f.s.x; f.n.y = f.s.y; return; }
    const fox: [number, number] = [this.fox.x, this.fox.y], last = f.trail[f.trail.length - 1];
    if (!f.goal && (!last || Math.hypot(fox[0] - last[0], fox[1] - last[1]) > 10)) f.trail.push(fox);   // heading for his spot: stop copying the detective's steps
    const gap = Math.max(Math.abs(fox[0] - f.s.x) / 50, Math.abs(fox[1] - f.s.y) / 88);   // 1 = the sprites just touch (they are tall, so further back above/below)
    if (!f.walking && gap > 1.7) f.walking = true;           // let the detective get a few steps ahead first
    if (f.walking && ((!f.goal && gap < 1.15) || !f.trail.length)) { f.walking = false; f.goal = false; }
    const spd = this.chars.rowan.walkSpeed1x;
    let face = f.face;
    if (f.walking) {
      let budget = 1 * dt * CHAR * this.depth(f.s.y) * (gap > 3 ? 1.25 : 1);   // his own walking speed (side / vertical like everyone), a little quicker if far behind
      let ux = 0, uy = 0;
      while (budget > 0 && f.trail.length) {
        const [tx, ty] = f.trail[0], dx = tx - f.s.x, dy = ty - f.s.y, d = Math.hypot(dx, dy);
        if (d < 0.5) { f.trail.shift(); continue; }
        ux = dx / d; uy = dy / d;
        const v = Math.hypot(ux * spd.side, uy * spd.vertical) * budget;   // px this frame along this leg
        if (v >= d) { f.s.setPosition(tx, ty); f.trail.shift(); budget *= 1 - d / v; }
        else { f.s.setPosition(f.s.x + ux * v, f.s.y + uy * v); budget = 0; }
      }
      if (ux || uy) face = Math.abs(ux) * spd.vertical >= Math.abs(uy) * spd.side * 0.9 ? (ux < 0 ? 'left' : 'right') : (uy < 0 ? 'up' : 'down');
    } else {
      const gate = this.room.doors.find(d => roomByName(d.to) === nextRoom());
      if (gate) {
        const dx = gate.rect[0] + gate.rect[2] / 2 - f.s.x, dy = gate.rect[1] + gate.rect[3] / 2 - f.s.y;
        face = Math.abs(dx) > Math.abs(dy) * 1.5 ? (dx < 0 ? 'left' : 'right') : (dy < 0 ? 'up' : 'down');
      }
    }
    // turn only once a new direction has held for a moment, so he doesn't flick between facings on a winding path
    if (face !== f.face) { f.turn = (f.turn ?? 0) + dt; if (f.turn > (f.walking ? 0.16 : 0.35)) { f.face = face; f.turn = 0; } } else f.turn = 0;
    const want = `rowan:${f.walking ? 'walk' : 'idle'}_${f.face}`;
    if (f.s.anims.currentAnim?.key !== want) {
      const a = this.chars.rowan.animations[want.split(':')[1]];
      f.s.setTexture(want).setOrigin(a.footAnchor[0] / a.frameWidth, a.footAnchor[1] / a.frameHeight).play(want);
    }
    f.s.setDepth(f.s.y).setScale(CHAR * this.depth(f.s.y));
    f.sh.setPosition(f.s.x, f.s.y).setDepth(f.s.y - 1).setScale(CHAR / 2 * this.depth(f.s.y));
    f.n.x = f.s.x; f.n.y = f.s.y;
  }
  // after "Search the annex": the detective and Rowan walk to the next door on the route by themselves and go through
  // both walk at once to their points, side by side, arriving together; then they stand facing `end`
  pairWalk(ft: [number, number], rt: [number, number], end: string, done: () => void) {
    const f = this.follower; if (!f) return done();
    const sp = this.chars.detective.walkSpeed1x, v = (sp.side + sp.vertical) / 2 * CHAR;   // px/s
    const dist = Math.max(Math.hypot(ft[0] - this.fox.x, ft[1] - this.fox.y), Math.hypot(rt[0] - f.s.x, rt[1] - f.s.y));
    const ms = Math.max(500, dist / v * 1000);
    state.busy = true; $('prompt').classList.add('hidden');
    const dir = (dx: number, dy: number) => (dy < -4 ? 'up' : Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 'left' : 'right') : 'down');   // heading away: their backs to us
    const play = (spr: Phaser.GameObjects.Sprite, c: string, anim: string) => {
      const a = this.chars[c].animations[anim];
      if (spr.anims.currentAnim?.key !== `${c}:${anim}`) spr.setTexture(`${c}:${anim}`).setOrigin(a.footAnchor[0] / a.frameWidth, a.footAnchor[1] / a.frameHeight).play(`${c}:${anim}`);
    };
    this.pair = true; this.facing = dir(ft[0] - this.fox.x, ft[1] - this.fox.y);
    f.face = dir(rt[0] - f.s.x, rt[1] - f.s.y); play(f.s, 'rowan', `walk_${f.face}`);
    this.tweens.add({ targets: this.fox, x: ft[0], y: ft[1], duration: ms, ease: 'Linear' });
    this.tweens.add({ targets: f.s, x: rt[0], y: rt[1], duration: ms, ease: 'Linear', onComplete: () => {
      this.facing = end; f.face = end; play(f.s, 'rowan', `idle_${end}`); f.trail = [];
      this.time.delayedCall(350, () => { this.pair = false; done(); });
    } });
  }
  // the next leg of an escort: walk to this room's door on the route and go through
  walkToNext() {
    if (!S.flags.has('rowanEscort') || !this.fox?.active || !this.follower) return;
    const next = nextRoom(); if (!next) return;
    const door = this.room.doors.find(d => roomByName(d.to) === next); if (!door) return;
    const [gx, gy] = DOOR_STOP[`${ROOM}>${next}`] ?? [door.rect[0] + door.rect[2] / 2, door.rect[1] + door.rect[3] + 8];
    const side = this.follower.s.x < this.fox.x ? -1 : 1;   // Rowan keeps to the side he is already on
    const rt: [number, number] = [gx + side * 46, gy + 4];
    if (!this.free(...rt)) rt[0] = gx - side * 46;
    const end = gy > H - 40 ? 'down' : 'up';
    this.pairWalk([gx, gy], rt, end, () => { Audio.sfx('door_open', { vol: 0.8 }); state.busy = false; travel(next, roomInfo().name.replace('’', "'")); });
  }
  // "Interview Alden": the two walk up to Alden in the library and he answers there (the request's lines, from the script)
  interview() {
    if (!this.follower) return;
    const q = (STORY.characters.rowan.requests as any[]).find(r => r.then);
    const alden = this.lives.find(l => l.who === 'alden');
    this.pairWalk([336, 268], [ROWAN_LIBRARY[0], ROWAN_LIBRARY[1]], 'up', () => {
      if (alden) { alden.face = 'down'; alden.glance = 99; }
      say(q.then as Line[], () => {
        report(apply(q.do, 'rowan', q.say));
        S.flags.delete('rowanEscort'); S.flags.delete('toLibrary'); S.flags.add('rowanInLibrary');
        const f = this.follower; this.follower = undefined;
        if (f) { this.npcs = this.npcs.filter(n => n !== f.n); f.n = { who: 'rowan', x: f.s.x, y: f.s.y }; this.npcs.push(f.n);   // he stays here for the rest of the case
          this.lives.push({ who: 'rowan', s: f.s, sh: f.sh, n: f.n, face: 'up', base: 'left', i: 0, t: 0, glance: 3, walking: false }); }
        if (alden) alden.glance = 6;
      });
    });
  }
  // background life: routines for the background people, glances for the suspects; everyone turns to the detective close by
  live(dt: number) {
    const frozen = state.busy || Menus.isOpen();
    const fx = this.fox.x, fy = this.fox.y;
    const dirTo = (dx: number, dy: number) => (Math.abs(dx) > Math.abs(dy) * 1.2 ? (dx < 0 ? 'left' : 'right') : (dy < 0 ? 'up' : 'down'));
    for (const l of this.lives) {
      if (!l.s.active) continue;
      const near = Math.hypot(fx - l.s.x, (fy - l.s.y) * 1.4) < 62;   // close enough to talk: look at the detective
      let face = l.face, walking = false;
      if (frozen) { /* dialogue, menus, cutscenes: everyone holds still */ }
      else if (near && !l.walking) face = dirTo(fx - l.s.x, fy - l.s.y);
      else if (l.steps) {
        const st = l.steps[l.i % l.steps.length];
        if (st.go) {
          const [tx, ty] = st.go, dx = tx - l.s.x, dy = ty - l.s.y, d = Math.hypot(dx, dy);
          const sp = this.chars[l.who].walkSpeed1x, v = Math.hypot(dx / (d || 1) * sp.side, dy / (d || 1) * sp.vertical) * CHAR * this.depth(l.s.y) * 0.75 * dt;
          const nx = d <= v ? tx : l.s.x + dx / d * v, ny = d <= v ? ty : l.s.y + dy / d * v;
          if (Math.hypot(fx - nx, (fy - ny) * 1.4) < 40) { /* the detective is in the way: wait */ }
          else if (d <= v) { l.s.setPosition(tx, ty); l.i++; }
          else { l.s.setPosition(nx, ny); walking = true; face = dirTo(dx, dy); }
        } else {
          l.t += dt; face = st.face ?? face;
          if (l.t * 1000 >= (st.wait ?? 0)) { l.t = 0; l.i++; }
        }
      } else {                                         // suspects: now and then a short look elsewhere, then back
        l.glance -= dt;
        if (l.glance <= 0) {
          if (face === l.base) { const o = ['left', 'right', 'up', 'down'].filter(d => d !== l.base && d !== { left: 'right', right: 'left', up: 'down', down: 'up' }[l.base]); face = o[Math.floor(Math.random() * o.length)]; l.glance = 1.6 + Math.random(); }
          else { face = l.base; l.glance = 6 + Math.random() * 7; }
        }
      }
      l.walking = walking; l.face = face;
      const anim = `${walking ? 'walk' : 'idle'}_${face}`;
      const key = `${l.who}:${anim}`;
      if (l.s.anims.currentAnim?.key !== key) {
        const a = this.chars[l.who].animations[anim];
        l.s.setTexture(key).setOrigin(a.footAnchor[0] / a.frameWidth, a.footAnchor[1] / a.frameHeight).play(key);
      }
      l.s.setDepth(l.s.y).setScale(CHAR * this.depth(l.s.y));
      l.sh.setPosition(l.s.x, l.s.y).setDepth(l.s.y - 1).setScale(CHAR / 2 * this.depth(l.s.y));
      l.n.x = l.s.x; l.n.y = l.s.y;
    }
  }
  // after the discovery: the escort ends, and Rowan stays in the annex where he stands
  settleRowan() {
    S.flags.delete('rowanEscort'); rowanInAnnex = true;
    const f = this.follower; this.follower = undefined;
    if (f) { f.s.destroy(); f.sh.destroy(); this.npcs = this.npcs.filter(n => n !== f.n); }
    const [x, y] = ROWAN_ANNEX;
    this.add.ellipse(x, y, 44, 12, 0x211c26, 0.38).setDepth(y - 1).setScale(CHAR / 2).setName('rowan');
    this.actor('rowan', 'idle_left', x, y).setName('rowan');
    this.npcs.push({ who: 'rowan', x, y });
  }

  depth(y: number) {
    const d = this.room.depthScale; if (!d) return 1;
    const t = Math.max(0, Math.min(1, (y - d[0]) / (d[2] - d[0])));
    return d[1] + (d[3] - d[1]) * t;
  }

  unstick() {
    if (this.free(this.fox.x, this.fox.y)) return;
    let best: [number, number] | null = null, bd = 1e9;
    for (let yy = 0; yy < H; yy += 3) for (let xx = 0; xx < W; xx += 3)
      if (this.free(xx, yy)) { const dd = (xx - this.fox.x) ** 2 + (yy - this.fox.y) ** 2; if (dd < bd) { bd = dd; best = [xx, yy]; } }
    if (best) this.fox.setPosition(best[0], best[1]);
  }

  free(x: number, y: number) {
    const k = this.depth(y), fw = 8 * CHAR * k;
    if ([...this.npcs, ...this.extras].some(n => !(n as { follow?: boolean }).follow && Math.abs(x - n.x) < 12 * CHAR && Math.abs(y - n.y) < 6)) return false;   // people are solid (not Rowan walking behind you)
    if (this.condProps.some(({ p, img }) => img.visible && p.block && x + fw > p.block[0] && x - fw < p.block[0] + p.block[2] && y > p.block[1] && y < p.block[1] + p.block[3])) return false;
    const art = this.room.furniture;
    if (art) {
      if (![[x, y], [x - fw, y], [x + fw, y]].every(([px, py]) => inPoly(px, py, this.room.walkable))) return false;
      const bw = 9 * CHAR * k, by0 = y - 40 * CHAR * k;
      return !art.some(a => {
        const small = a[2] <= 60, low = a[4] === 1, sprite = a[4] === 2;
        const M = small ? 0 : 4;
        if (!(x + bw + M > a[0] && x - bw - M < a[0] + a[2] && y > a[1] && by0 < a[1] + a[3])) return false;
        if (y >= a[1] + a[3] + (small ? 6 : 16) + M) return false;
        if (sprite && y < a[1] + a[3] - 16) return false;
        if (low && y <= a[1] + 22) return false;
        return true;
      });
    }
    const pts: [number, number][] = [[x, y], [x - fw, y], [x + fw, y], [x - fw, y - 3], [x + fw, y - 3]];
    return pts.every(([px, py]) => inPoly(px, py, this.room.walkable) && !this.room.collision.some(r => inRect(px, py, r)));
  }

  interact() {
    if (!$('choices').classList.contains('hidden')) return;
    if (!$('dlg').classList.contains('hidden')) return advanceDialogue();
    if (state.busy || !this.near) return;
    if (S.phase === 'finalized') return endCard();                     // finalized: restart or solution reveal only
    const n = this.near;
    if (n.kind === 'npc') return talk(n.who!);
    if (n.kind === 'door') {
      const d = this.room.doors[n.idx], name = d.to.replace(/\s*\(.*\)$/, ''), to = roomByName(d.to);
      if (S.phase === 'briefing' && ROOM === 'corridor_and_entrance') { Audio.sfx('latch', { vol: 0.9 }); return say([STORY.doorLines.briefingLocked as Line]); }
      const lock = roomInfo().doorLocks?.[name];
      const needRowan = to === 'old_records_annex' && !S.flags.has('deathFound') && !S.flags.has('rowanEscort');
      if ((lock && !cond(lock)) || needRowan) { Audio.sfx('latch', { vol: 0.9 }); return say([STORY.doorLines.rowanLocked as Line]); }
      if (!to) return toast('THIS WAY IS NOT OPEN YET', '/ui/ui_icon_padlock.png');
      Audio.sfx('door_open', { vol: 0.8 });
      return travel(to, roomInfo().name.replace('’', "'"));
    }
    const h = this.hots[n.idx];
    if (h.if && !cond(h.if)) return h.else ? say(h.else) : toast('NOTHING TO DO HERE YET', '/ui/ui_icon_exclaim.png');
    if (h.evidence) inspect(h.evidence, h.more ?? []);
    else if (h.context) say(CONTEXT(h.context).map(l => [l.who, l.mood, l.text] as Line));
    else if (h.say) say(h.say, () => apply(h.do, 'detective', ''));
  }

  update(_t: number, dtMs: number) {
    if (!this.fox || !this.fox.active || !this.fox.anims) return;   // between rooms: the old sprite is gone, the new one not built yet
    if (!this.pair && !this.free(this.fox.x, this.fox.y)) this.unstick();
    const k = this.keys, dt = dtMs / 1000;
    let vx = 0, vy = 0;
    if (this.pair) { /* the annex walk moves both of them */ } else if (!state.busy) {
      if (k.LEFT.isDown || k.A.isDown || touchDir.left) vx = -1; else if (k.RIGHT.isDown || k.D.isDown || touchDir.right) vx = 1;
      if (k.UP.isDown || k.W.isDown || touchDir.up) vy = -1; else if (k.DOWN.isDown || k.S.isDown || touchDir.down) vy = 1;
    }
    const spd = this.chars.detective.walkSpeed1x;
    const run = !!(vx || vy) && this.keys.SHIFT.isDown, pace = run ? 1.7 : 1;   // hold Shift to walk faster
    if (vx || vy) {
      const k = this.depth(this.fox.y);
      const sx = vx * spd.side * CHAR * k * dt * pace, sy = vy * spd.vertical * CHAR * k * dt * pace;
      const nx = this.fox.x + sx, ny = this.fox.y + sy, fx = this.fox.x, fy = this.fox.y;
      if (this.free(nx, ny)) this.fox.setPosition(nx, ny);
      else if (sx && this.free(nx, fy)) this.fox.x = nx;
      else if (sy && this.free(fx, ny)) this.fox.y = ny;
      else {
        const step = Math.max(Math.abs(sx), Math.abs(sy)) || 1;
        for (let k = 1; k <= 10; k++) {
          if (sx && !sy) {
            if (this.free(nx, fy - k)) { this.fox.y -= Math.min(step, k); break; }
            if (this.free(nx, fy + k)) { this.fox.y += Math.min(step, k); break; }
          }
          if (sy && !sx) {                             // walking up/down against a corner: edge sideways round it
            if (this.free(fx + k, ny)) { this.fox.x += Math.min(step, k); break; }
            if (this.free(fx - k, ny)) { this.fox.x -= Math.min(step, k); break; }
          }
        }
      }
      this.facing = vx ? (vx < 0 ? 'left' : 'right') : (vy < 0 ? 'up' : 'down');
    }
    const moved = Math.abs(this.fox.x - (this.lastPos?.[0] ?? this.fox.x)) + Math.abs(this.fox.y - (this.lastPos?.[1] ?? this.fox.y)) > 0.01;
    if (moved) { this.stride += Math.hypot(this.fox.x - this.lastPos![0], this.fox.y - this.lastPos![1]); if (this.stride > 26) { this.stride = 0; const f = this.floorAt(this.fox.x, this.fox.y); Audio.pick(f === 'wood' ? 'step' : `step_${f}`, 6, { vol: STEP_VOL[f], spread: 0.1 }); } }
    this.lastPos = [this.fox.x, this.fox.y];
    const want = `detective:${moved ? 'walk' : 'idle'}_${this.facing}`;
    if (this.fox.anims.currentAnim?.key !== want) {
      const a = this.chars.detective.animations[want.split(':')[1]];
      this.fox.setTexture(want).setOrigin(a.footAnchor[0] / a.frameWidth, a.footAnchor[1] / a.frameHeight).play(want);
    }
    this.fox.anims.timeScale = run ? 1.6 : 1;          // the walk cycle keeps up with the faster pace
    this.fox.setDepth(this.fox.y).setScale(CHAR * this.depth(this.fox.y));
    const hw = 9 * CHAR * this.depth(this.fox.y);
    for (const { p, img } of this.condProps) {
      if (p.if && img.visible !== cond(p.if)) img.setVisible(cond(p.if));
      if (p.over !== undefined) img.setDepth(this.fox.y < p.over ? this.fox.y + 0.5 : p.depth);   // behind it: drawn over the detective; otherwise under
    }
    for (const { o, img } of this.occ)
      img.setVisible(this.fox.y < o.depth && this.fox.x + hw > o.rect[0] && this.fox.x - hw < o.rect[0] + o.rect[2]);
    this.foxShadow.setPosition(this.fox.x, this.fox.y).setDepth(this.fox.y - 1).setScale(CHAR / 2 * this.depth(this.fox.y));
    this.follow(dt);
    this.live(dt);
    this.findNear();
  }

  // what the fox is standing on: red carpets and rugs are read from the floor art itself, everything else is the room's floor
  floorAt(x: number, y: number): Floor {
    if (CARPET[ROOM]) return CARPET[ROOM].some(r => inRect(x, y, r)) ? 'carpet' : FLOOR[ROOM] ?? 'wood';
    const c = this.textures.getPixel(Math.floor(x / SCALE), Math.floor((y - 2) / SCALE), `bg:${ROOM}`);   // red runner on grey stone: the art itself says
    if (c && c.red > 70 && c.red > c.green * 2.2 && c.red > c.blue * 2) return 'carpet';
    return FLOOR[ROOM] ?? 'wood';
  }

  findNear() {
    if (!this.fox?.active) return;
    const x = this.fox.x, y = this.fox.y;
    let best: Room['near'] = null;
    let nd = 96;
    // each door's trigger reaches as far as the fox can actually stand (the floor edge and the fox's size near the bottom vary per room)
    this.doorPad ??= this.room.doors.map(d => {
      for (let pad = 0; pad <= 120; pad += 4) {
        for (let px = d.rect[0] - pad; px <= d.rect[0] + d.rect[2] + pad; px += 4)
          for (let py = d.rect[1] - pad; py <= d.rect[1] + d.rect[3] + pad; py += 2) if (this.free(px, py)) return Math.max(30, pad + 12);
      }
      return 30;
    });
    this.room.doors.forEach((d, i) => {                 // standing in a doorway: the door wins over people and objects nearby
      if (!best && inRect(x, y, d.rect, this.doorPad![i])) best = { kind: 'door', idx: i, label: 'To ' + d.to.replace(/\s*\(.*\)$/, ''), x: d.rect[0] + d.rect[2] / 2, y: d.rect[1] };
    });
    if (best) {                                          // ...unless someone is standing right beside you and nearer than the doorway's middle
      const dd = this.room.doors[(best as { idx: number }).idx].rect, door = Math.hypot(x - (dd[0] + dd[2] / 2), y - (dd[1] + dd[3] / 2));
      const p = this.npcs.map(n => ({ n, d: Math.hypot(x - n.x, y - n.y) })).sort((a, b) => a.d - b.d)[0];
      if (p && p.d < 30 && p.d < door) best = null;   // only someone right beside you beats the doorway (the warden guards the security door)
    }
    if (!best) for (const n of this.npcs) {               // nearest person within reach
      const d = Math.hypot(x - n.x, y - n.y);
      if (d < nd) { nd = d; best = { kind: 'npc', idx: 0, who: n.who, label: 'Talk to ' + speaker(n.who).name.charAt(0) + speaker(n.who).name.slice(1).toLowerCase(), x: n.x, y: n.y - 100 }; }
    }
    // objects: the nearest in reach. Standing squarely in front of one, it beats a person unless they are right beside you (and beats a doorway's edge)
    let bestD = 1e9, hot: Room['near'] = null;
    if (!best || best.kind !== 'door' || !inRect(x, y, this.room.doors[best.idx].rect, 4)) this.hots.forEach((h, i) => {
      const cx = h.rect[0] + h.rect[2] / 2, d = Math.abs(x - cx);
      if (inReach(x, y, h.rect) && d < bestD) { bestD = d; hot = { kind: 'hot', idx: i, label: h.label, x: cx, y: h.rect[1], lx: h.rect[0], rx: h.rect[0] + h.rect[2] }; }
    });
    if (hot) {
      const r = this.hots[(hot as { idx: number }).idx].rect, inFront = x >= r[0] && x <= r[0] + r[2];
      if (!best || (inFront && (best.kind === 'door' || nd >= 40)) || (best.kind === 'npc' && nd >= 56)) best = hot;   // an object in reach beats a person who isn't right beside you
    }
    this.near = best;
    const p = $('prompt');
    if (!best || state.busy) { p.classList.add('hidden'); return; }
    p.classList.remove('hidden');
    p.querySelector('span')!.textContent = best.label.toUpperCase();
    const s = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--s'));
    const v = this.cameras.main.worldView;
    const zoom = this.cameras.main.zoom, ox = (best.x - v.x) * zoom, top = Math.max(26, (best.y - v.y) * zoom);
    if (best.rx !== undefined) {
      const right = (best.rx - v.x) * zoom, left = (best.lx! - v.x) * zoom, flip = right > VW - 150;
      p.style.left = `${(flip ? left : right) * s}px`; p.style.top = `${top * s}px`;
      p.style.transform = flip ? 'translate(-100%, -60%)' : 'translate(-10%, -60%)';
    } else { p.style.left = `${ox * s}px`; p.style.top = `${top * s}px`; p.style.transform = 'translate(-50%, -100%)'; }
    const fr = this.fox.getBounds(), pr = p.getBoundingClientRect(), gr = (document.querySelector('#game canvas') as HTMLElement).getBoundingClientRect();
    const k2 = gr.width / VW, fx0 = gr.left + (fr.x - v.x) * zoom * k2, fy0 = gr.top + (fr.y - v.y) * zoom * k2;
    const fx1 = fx0 + fr.width * zoom * k2, fy1 = fy0 + fr.height * zoom * k2;
    if (pr.right > fx0 && pr.left < fx1 && pr.bottom > fy0 && pr.top < fy1) {
      p.style.left = `${((fr.centerX - v.x) * zoom) * s}px`; p.style.top = `${Math.max(14, (fr.y - v.y) * zoom - 2) * s}px`;
      p.style.transform = 'translate(-50%, -100%)';
    }
  }
}

function fit() {
  const s = Math.max(1, Math.floor(Math.min((innerWidth - 16) / (VW + 32), (innerHeight - 16) / (VH + 32)) * 20) / 20);
  document.documentElement.style.setProperty('--s', String(s));
}
addEventListener('resize', fit); fit();

const game = new Phaser.Game({
  type: Phaser.AUTO, parent: 'game', width: VW, height: VH, pixelArt: true, roundPixels: true,
  backgroundColor: '#100c12', scale: { mode: Phaser.Scale.NONE }, scene: Room,
});

// ------------------------------------------------------------------ menus: sign-in -> start -> case
function resetCase() {
  resetStory(); asked.clear(); state.tutorial = false; state.fox = null;
  if (URL_ROOM) S.room = URL_ROOM;
  closeInspect(); closeNotebook(); $('present').classList.add('hidden'); $('cover').classList.add('hidden');
  $('dlg').classList.add('hidden'); $('choices').classList.add('hidden');
  if (S.room !== ROOM) travel(S.room, null); else if (scene?.fox?.active) scene.fox.setPosition(...scene.spawn);
}
// entering the case: the opening call plays once for a new case; a finalized case shows its ending
function begin() {
  if (S.phase === 'finalized') return endCard();
  if (S.phase === 'opening' && !URL_ROOM) opening();
  else if (S.phase === 'opening') S.phase = 'investigation';             // ?room= testing skips the call
}
Menus.init({
  hold: () => { state.busy = true; },
  start: () => { Menus.close(); state.busy = !$('dlg').classList.contains('hidden');   // back into an open conversation: still held
    (document.querySelector('#game canvas') as HTMLElement | null)?.focus(); if (S.phase !== 'opening' && S.phase !== 'finalized') storyMusic(); Audio.ambience('rain', RAIN[ROOM] ?? 0.2); begin(); },
  reset: resetCase,
  getProgress: () => ({ ...saveStory(), tutorial: state.tutorial, fox: scene?.fox?.active ? [Math.round(scene.fox.x), Math.round(scene.fox.y)] : state.fox, v: 2 }),   // mid room change the sprite is being rebuilt
  setProgress: (raw: unknown) => {
    const p = raw as any;
    resetCase(); loadStory(p); state.tutorial = !!p.tutorial;
    const room = URL_ROOM || p.room || 'corridor_and_entrance';
    S.room = room; state.fox = p.fox ?? null;
    if (room !== ROOM || scene) travel(room, null);
    state.fox = p.fox ?? null;
  },
  settings, defaults: DEFAULTS, saveSettings, toast,
  theory: { available: theoryAvailable, open: () => { Menus.close(); openTheory(); } },
  finalized: () => S.phase === 'finalized',
  showEnding: () => { Menus.close(); endCard(); },
  where: () => ({ room: ROOM, phase: S.phase }),
  loading: sc => {                                   // preview: fill the bar over the scene, then back to the gallery
    Loading.show(sc === 'blackwater' ? 'LOADING THE BACKSTORY' : 'LOADING THE CASE', sc); let p = 0;
    const t = setInterval(() => { p += 0.07; Loading.set(p); if (p >= 1) { clearInterval(t); Loading.hide(); setTimeout(() => Menus.gallery(), 500); } }, 160);
  },
});
// boot loading: the art every first screen needs, plus the first room (Phaser loader)
let bootArt = 0, bootRoom = 0;
// once the title is up, fetch every in-game picture quietly at low priority (list written by the build: prefetch.json), so rooms, portraits and
// evidence are already in the browser's cache when they're first needed. Skipped on data saver and very slow connections.
let prefetched = false;
function prefetchArt() {
  if (prefetched) return; prefetched = true;
  const c = (navigator as any).connection; if (c?.saveData || /(^|-)2g$/.test(c?.effectiveType ?? '')) return;
  fetch('/prefetch.json').then(r => (r.ok ? r.json() : [])).then((list: string[]) => {
    let i = 0;
    const next = () => { if (i >= list.length) return; const img = new Image(); (img as any).fetchPriority = 'low'; img.decoding = 'async'; img.onload = img.onerror = () => setTimeout(next, 20); img.src = list[i++]; };
    for (let k = 0; k < 3; k++) next();                // three at a time, so the game itself always gets the bandwidth first
  }).catch(() => { /* dev server: no list */ });
}
// dev server only: /?room=<id> skips the title screens and drops straight into that room (&dead: after the death is found)
let jumped = false;
function devJump() {
  if (jumped || !DEV || !URL_ROOM) return; jumped = true;
  resetCase(); S.phase = 'investigation'; Menus.close(); state.busy = false;
  if (Q.has('annex')) { S.evidence.add(KEY_OF.E13); S.evidence.add(KEY_OF.E07); }
  if (Q.has('interview')) { S.evidence.add(KEY_OF.E20); S.evidence.add(KEY_OF.E21); }   // &interview (with &dead): Rowan's "Interview Alden" is ready to ask   // &annex: Rowan's "Search the annex" is ready to ask
  if (Q.has('dead')) { S.flags.add('annexAuthorized'); S.flags.add('deathFound'); S.phase = 'death'; rowanInAnnex = true; if (ROOM === 'old_records_annex') travel(ROOM, null); }   // &dead: after the annex discovery
  if (Q.has('theory')) {                           // &theory: the final theory, with the death found and every piece of evidence in hand
    S.flags.add('annexAuthorized'); S.flags.add('deathFound'); S.phase = 'death';
    for (const id of Object.keys(KEY_OF)) S.evidence.add(KEY_OF[id]);
    setTimeout(openTheory, 200);
  }
  if (Q.has('prologue')) {                          // &prologue: play the Blackwater backstory (after a click: browsers only allow sound after one)
    state.busy = true; toast('CLICK OR PRESS ANY KEY TO PLAY THE BACKSTORY', '/ui/ui_icon_exclaim.png');
    const go = () => { removeEventListener('pointerdown', go); removeEventListener('keydown', go); setTimeout(() => prologue(() => { state.busy = false; }), 60); };
    addEventListener('pointerdown', go); addEventListener('keydown', go);
  }
  (document.querySelector('#game canvas') as HTMLElement | null)?.focus();
}
let voicesFetched = false;
function prefetchVoices() {                            // every recorded line, quietly, two at a time (5.8 MB in all)
  if (voicesFetched) return; voicesFetched = true;
  const c = (navigator as any).connection; if (c?.saveData || /(^|-)2g$/.test(c?.effectiveType ?? '')) return;
  const urls = [...new Set(allLines().map(l => take(l.who, l.text)).filter(Boolean) as string[])];
  let i = 0; const next = () => { if (i < urls.length) fetch(urls[i++], { priority: 'low' } as RequestInit).catch(() => {}).finally(() => setTimeout(next, 30)); };
  next(); next();
}
const bootTick = () => { Loading.set(bootArt * 0.6 + bootRoom * 0.4); if (bootArt >= 1 && bootRoom >= 1) { Loading.hide(); setTimeout(prefetchArt, 1500); setTimeout(prefetchVoices, 2500); setTimeout(devJump, 300); } };
Loading.show('LOADING THE CASE', 'case');
// browsers that cannot run the game at all: the broken projector, before anything else
if (!document.createElement('canvas').getContext || !((window as any).AudioContext || (window as any).webkitAudioContext)) Menus.stateScreen('broken');
setTimeout(() => { if ((bootArt < 1 || bootRoom < 1) && !Q.has('loading')) Menus.stateScreen('closed'); }, 45000);   // never finished loading
addEventListener('error', () => { if (bootRoom < 1 && !Menus.stateShown) Menus.stateScreen('closed'); });               // crashed while loading
document.documentElement.classList.add('boot');
if (Q.has('loading')) {
  const sc = Q.get('loading'); Loading.show(sc === 'blackwater' ? 'LOADING THE BACKSTORY' : 'LOADING THE CASE', sc === 'blackwater' ? 'blackwater' : 'case');          // /?loading : preview the loading bar, filling in a loop
  let p = 0; Loading.hold(); setInterval(() => { p = p >= 1 ? 0 : p + 0.05; Loading.set(p); }, 180);
}
Loading.images(['/ui/title_anim/base.png', '/ui/title_anim/fx_sheet.png', '/ui/ui_frame_stone_room.png', '/ui/ui_dialogue_panel.png', '/ui/ui_btn2_ornate_default.png', '/ui/ui_btn2_brown_default.png',
  '/ui/ui_btn2_brown_hover.png', '/ui/ui_btn2_parchment_default.png', '/ui/ui_btn2_red_default.png', '/ui/ui_backdrop_brick.png', '/ui/ui_backdrop_brick_cover.png', '/ui/ui_nb_turn_sheet.png', '/ui/ui_nb_open_sheet.png', '/ui/ui_logo_case_closed.png'],
  p => { bootArt = p; bootTick(); if (p >= 1 && Loading.failed) Menus.stateScreen('broken'); });
if (DEV) Object.assign(window as any, { game, dev: { travel, talk, openTheory, finish, endCard, allLines, takeCount, unlisted, get scene() { return scene; } } });   // test handles (dev server only)
state.busy = true;                                   // menus first
setInterval(Menus.autosave, 3000);

$('bSettings').onclick = () => { if (Menus.isOpen()) return; closeInspect(); closeNotebook(); state.busy = true; Menus.settings(() => { Menus.close(); state.busy = false; }); };
const inCase = () => !Menus.isOpen() && !!scene;
addEventListener('blur', () => { if (inCase() && $('dlg').classList.contains('hidden') && $('present').classList.contains('hidden')) { closeInspect(); closeNotebook(); state.busy = true; Menus.pause(); } });
// connection lost during play: the cut-telegraph screen pauses the case; it lifts by itself when the line is back
const resumeAfterState = () => { Menus.closeState(); state.busy = false; if (S.phase !== 'opening' && S.phase !== 'finalized') storyMusic(); Audio.ambience('rain', RAIN[ROOM] ?? 0.2); };
addEventListener('offline', () => {
  if (Menus.isOpen() || state.busy || bootArt < 1 || bootRoom < 1) return toast('CONNECTION LOST', '/ui/ui_icon_warning.png');
  state.busy = true; Menus.stateScreen('offline', resumeAfterState);
});
addEventListener('online', () => { if (Menus.stateShown === 'offline') resumeAfterState(); toast('CONNECTION RESTORED', '/ui/ui_icon_tick.png'); });
