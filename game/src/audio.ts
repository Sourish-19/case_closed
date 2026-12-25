// Music + sound system. All audio is CC0 (assets/audio/CREDITS.md).
//   music:    one track at a time, crossfaded (title, investigation, tension, backstory, ending)
//   ambience: rain bed under the rooms, with its own level; thunder one-shots for the lightning
//   sfx:      decoded once, played through Web Audio with a small pitch spread so repeats don't sound mechanical
// Browsers only allow sound after a user gesture, so everything waits for the first click / key press.
type Settings = { music: boolean; sound: boolean; musicVol?: number; soundVol?: number };

let ctx: AudioContext | null = null, ambDuck: GainNode, master: GainNode, musicBus: GainNode, ambBus: GainNode, sfxBus: GainNode, voiceBus: GainNode, duckGain: GainNode;
let S: Settings = { music: true, sound: true };
const buffers = new Map<string, Promise<AudioBuffer | null>>();

function init() {
  if (ctx) return;
  ctx = new AudioContext();
  master = ctx.createGain(); master.connect(ctx.destination);
  duckGain = ctx.createGain(); duckGain.connect(master);                    // music dips while a voice line plays
  musicBus = ctx.createGain(); musicBus.connect(duckGain);
  voiceBus = ctx.createGain(); voiceBus.connect(master);
  ambDuck = ctx.createGain(); ambDuck.connect(master);                      // the rain bed dips a little under voices too
  ambBus = ctx.createGain(); ambBus.connect(ambDuck);
  sfxBus = ctx.createGain(); sfxBus.connect(master);
  apply(S);
  if (wantMusic) music(wantMusic, true);
  if (wantAmb) ambience(wantAmb, wantAmbVol);
}
// unlock on the first gesture
const unlock = () => { init(); ctx!.resume(); removeEventListener('pointerdown', unlock, true); removeEventListener('keydown', unlock, true); };
addEventListener('pointerdown', unlock, true); addEventListener('keydown', unlock, true);

export function apply(s: Settings) {
  S = s;
  if (!ctx) return;
  const t = ctx.currentTime;
  const g = (v: number | undefined, d: number) => { const x = v ?? d; return Math.pow(x > 1 ? x / 5 : x, 1.6); };   // 0-1 slider, perceptual curve (old 1-5 pip saves still read)
  musicBus.gain.setTargetAtTime(s.music ? g(s.musicVol, 0.6) * 0.8 : 0, t, 0.15);
  ambBus.gain.setTargetAtTime(s.sound ? g(s.soundVol, 0.8) : 0, t, 0.15);
  sfxBus.gain.setTargetAtTime(s.sound ? g(s.soundVol, 0.8) : 0, t, 0.05);
  voiceBus.gain.setTargetAtTime(s.sound ? g(s.soundVol, 0.8) : 0, t, 0.05);
}

// ---------------------------------------------------------------- music (streamed elements, crossfaded)
type Track = { el: HTMLAudioElement; gain: GainNode; name: string };
let current: Track | null = null, wantMusic: string | null = null;
// per-track trim to one loudness (measured integrated LUFS: backstory -17.7, investigation -18.5, tension -18.7, ending -19.0, title -19.2 -> all -18.7)
const TRIM: Record<string, number> = { backstory: 0.89, investigation: 0.98, tension: 1, ending: 1.04, title: 1.06 };
export function music(name: string | null, force = false) {
  if (!force && name === wantMusic) return;
  wantMusic = name;
  if (!ctx) return;                                          // starts when audio unlocks
  const t = ctx.currentTime, FADE = 1.4;
  if (current) {
    const old = current; old.gain.gain.cancelScheduledValues(t); old.gain.gain.setValueAtTime(old.gain.gain.value, t); old.gain.gain.linearRampToValueAtTime(0, t + FADE);
    setTimeout(() => { old.el.pause(); old.el.src = ''; }, FADE * 1000 + 100);
    current = null;
  }
  if (!name) return;
  const el = new Audio(`/audio/music/${name}.ogg`); el.loop = true; el.crossOrigin = 'anonymous';
  const gain = ctx.createGain(); gain.gain.value = 0;
  ctx.createMediaElementSource(el).connect(gain); gain.connect(musicBus);
  el.play().catch(() => {});
  gain.gain.linearRampToValueAtTime(TRIM[name] ?? 1, t + FADE);
  current = { el, gain, name };
}

// ---------------------------------------------------------------- ambience (rain bed)
let amb: Track | null = null, wantAmb: string | null = null, wantAmbVol = 0.3;
export function ambience(name: string | null, vol = 0.3) {
  wantAmb = name; wantAmbVol = vol;
  if (!ctx) return;
  const t = ctx.currentTime;
  if (amb && amb.name === name) { amb.gain.gain.setTargetAtTime(vol, t, 0.6); return; }   // same bed, new level (room change)
  if (amb) { const old = amb; old.gain.gain.setTargetAtTime(0, t, 0.5); setTimeout(() => { old.el.pause(); old.el.src = ''; }, 2500); amb = null; }
  if (!name) return;
  const el = new Audio(`/audio/ambience/${name}.ogg`); el.loop = true; el.crossOrigin = 'anonymous';
  const gain = ctx.createGain(); gain.gain.value = 0;
  ctx.createMediaElementSource(el).connect(gain); gain.connect(ambBus);
  el.play().catch(() => {}); gain.gain.setTargetAtTime(vol, t, 0.8);
  amb = { el, gain, name };
}

// ---------------------------------------------------------------- sound effects
function buffer(path: string) {
  if (!buffers.has(path)) buffers.set(path, fetch(path).then(r => r.arrayBuffer()).then(b => ctx!.decodeAudioData(b)).catch(() => null));
  return buffers.get(path)!;
}
export function sfx(name: string, opts: { vol?: number; rate?: number; spread?: number; bus?: 'sfx' | 'amb' } = {}) {
  if (!ctx || !S.sound) return;
  const path = name.includes('/') ? name : `/audio/sfx/${name}.ogg`;
  buffer(path).then(b => {
    if (!b || !ctx) return;
    const src = ctx.createBufferSource(); src.buffer = b;
    const spread = opts.spread ?? 0.06;
    src.playbackRate.value = (opts.rate ?? 1) * (1 + (Math.random() * 2 - 1) * spread);
    const g = ctx.createGain(); g.gain.value = opts.vol ?? 1;
    src.connect(g); g.connect(opts.bus === 'amb' ? ambBus : sfxBus); src.start();
  });
}
// one of several variants (footsteps, page flips)
export const pick = (base: string, n: number, opts?: Parameters<typeof sfx>[1]) => sfx(`${base}_${Math.floor(Math.random() * n) + (base.startsWith('step') ? 0 : 1)}`, opts);
// warm the cache for sounds that must react instantly
export function preload(names: string[]) { if (ctx) for (const n of names) buffer(`/audio/sfx/${n}.ogg`); }

// ---------------------------------------------------------------- interface sounds for every kit control, from one place
const CONTROLS = '.kbtn, .kicon, .btn, .choice, .pitem, .mnav, .nbtab, .nbturn, .mturn, .mlink, .kcase, .pskip, #hud button, li.ev';
let lastHover: Element | null = null;
document.addEventListener('pointerover', e => {
  const c = (e.target as HTMLElement).closest?.(CONTROLS);
  if (c && c !== lastHover && !(c as HTMLButtonElement).disabled) sfx('ui_hover', { vol: 0.35, spread: 0.04 });
  lastHover = c;
}, true);
document.addEventListener('click', e => {
  const c = (e.target as HTMLElement).closest?.(CONTROLS) as HTMLElement | null;
  if (!c) return;
  if ((c as HTMLButtonElement).disabled) return sfx('ui_locked', { vol: 0.6 });
  const label = (c.textContent || c.getAttribute('aria-label') || '').trim().toUpperCase();
  if (/^(BACK|CANCEL|CLOSE|NOT NOW|KEEP|STAY|‹)/.test(label) || c.classList.contains('prev')) sfx('ui_back', { vol: 0.7 });
  else if (c.classList.contains('kicon')) sfx('ui_toggle', { vol: 0.7 });
  else if (c.classList.contains('nbturn') || c.classList.contains('mturn') || c.classList.contains('nbtab') || c.classList.contains('mnav')) { /* the page-turn sound plays with the animation */ }
  else sfx('ui_click', { vol: 0.75 });
}, true);
// keyboard focus moving between buttons gets the same soft tick
document.addEventListener('focusin', e => { if ((e.target as HTMLElement).matches?.(CONTROLS) && (e.target as HTMLElement).matches(':focus-visible')) sfx('ui_hover', { vol: 0.3 }); });

// debug readout for tests: what is playing right now
export const debug = () => ({ speaking: !!voiceEl, ctx: ctx?.state ?? 'locked', music: current?.name ?? null, playing: !!current && !current.el.paused, ambience: amb?.name ?? null, ambVol: amb ? Math.round(amb.gain.gain.value * 100) / 100 : 0, decoded: [...buffers.keys()].length, loaded: [...buffers.keys()].map(k => k.split('/').pop()) });
if (import.meta.env.DEV) (window as any).audio = { debug };   // dev server only


// ---------------------------------------------------------------- voices
// recorded line: plays on the voice bus, music ducks underneath; returns a stop function
let voiceEl: HTMLAudioElement | null = null;
// takes are loaded ahead of time (a conversation's lines when it starts, the rest quietly in the background), so a line's
// voice is ready the moment its text appears; each element is wired to the voice bus once and reused
const vcache = new Map<string, HTMLAudioElement>(), wired = new WeakSet<HTMLAudioElement>();
export function preloadVoice(url: string | null) {
  if (!url || vcache.has(url)) return;
  const el = new Audio(); el.crossOrigin = 'anonymous'; el.preload = 'auto'; el.src = url; el.load();
  vcache.set(url, el);
}
// resolves once a take can play through (or fails, or 8 s pass): used to load the backstory's voices with its pictures
export function voiceReady(url: string): Promise<void> {
  preloadVoice(url); const el = vcache.get(url)!;
  if (el.readyState >= 4) return Promise.resolve();
  return new Promise(ok => { const t = setTimeout(ok, 8000); const done = () => { clearTimeout(t); ok(); };
    el.addEventListener('canplaythrough', done, { once: true }); el.addEventListener('error', done, { once: true }); });
}
// onStart fires when the voice is actually audible (or at once when there is no sound), so text can start with it
export function voice(url: string, onEnd?: () => void, onStart?: () => void) {
  stopVoice();
  if (!ctx || !S.sound) { onStart?.(); return; }
  preloadVoice(url);
  const el = vcache.get(url)!;
  if (!wired.has(el)) { ctx.createMediaElementSource(el).connect(voiceBus); wired.add(el); }
  duckGain.gain.setTargetAtTime(0.35, ctx.currentTime, 0.12);
  ambDuck.gain.setTargetAtTime(0.6, ctx.currentTime, 0.2);
  el.onended = () => { if (voiceEl === el) { voiceEl = null; unduck(); onEnd?.(); } };
  el.onplaying = () => { el.onplaying = null; onStart?.(); };
  el.currentTime = 0;
  el.play().catch(() => { el.onplaying = null; onStart?.(); }); voiceEl = el;
}
const unduck = () => { if (ctx) { duckGain.gain.setTargetAtTime(1, ctx.currentTime, 0.35); ambDuck.gain.setTargetAtTime(1, ctx.currentTime, 0.5); } };
export function stopVoice() { if (voiceEl) { voiceEl.pause(); voiceEl = null; unduck(); } }
export const speaking = () => !!voiceEl;

// blip voice: a short synthesised syllable per character while text types (used when there is no recording)
const BLIP: Record<string, { f: number; type: OscillatorType; formant: number }> = {
  detective: { f: 150, type: 'triangle', formant: 1100 }, rowan: { f: 105, type: 'square', formant: 700 },
  alden: { f: 120, type: 'triangle', formant: 850 }, walter: { f: 112, type: 'sawtooth', formant: 650 },
  clara: { f: 215, type: 'triangle', formant: 1500 }, edgar: { f: 140, type: 'square', formant: 950 },
  npc_warden_wolf: { f: 100, type: 'square', formant: 650 }, npc_janitor_raccoon: { f: 115, type: 'sawtooth', formant: 700 },
  npc_clerk_beaver: { f: 200, type: 'triangle', formant: 1400 }, npc_librarian_cat: { f: 230, type: 'triangle', formant: 1600 },
};
export function blip(who: string) {
  if (!ctx || !S.sound) return;
  const v = BLIP[who] ?? BLIP.detective, t = ctx.currentTime;
  const o = ctx.createOscillator(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  o.type = v.type; o.frequency.value = v.f * (0.88 + Math.random() * 0.26);          // syllables wander a little
  f.type = 'bandpass'; f.frequency.value = v.formant * (0.9 + Math.random() * 0.2); f.Q.value = 2.2;
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(0.32, t + 0.008); g.gain.exponentialRampToValueAtTime(0.001, t + 0.075);
  o.connect(f); f.connect(g); g.connect(voiceBus); o.start(t); o.stop(t + 0.09);
}
