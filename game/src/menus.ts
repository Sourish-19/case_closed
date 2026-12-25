// Start flow, menus and every kit-built state (dialogs, save/recovery, info pages, controls) from the custom UI kit (assets/ui).
// Buttons use the kit's own state art (default / hover / pressed / disabled / selected), not CSS effects.
// Open /?states to preview every state from one list.
import { auth, type User } from './auth';
import { closeBook, openBook, restBook, turnPage } from './book';
import { STORY } from './story';
import * as Audio from './audio';
import { sendReport, reportsReady } from './report';

export type Settings = { music: boolean; sound: boolean; subtitles: boolean; textSpeed: number; reducedMotion: boolean; largeText: boolean; musicVol: number; soundVol: number };
export type Hooks = {
  start(): void;                    // hide menus, give control back to the game
  hold(): void;                     // freeze the game while a menu or dialog is up
  reset(): void;                    // clear the case (new case / restart)
  getProgress(): unknown;           // serialisable case progress
  setProgress(p: unknown): void;
  settings: Settings;
  defaults: Settings;
  saveSettings(): void;
  toast(msg: string, icon?: string): void;
  theory: { available(): boolean; open(): void };
  finalized(): boolean;
  showEnding(): void;
  where?(): { room: string; phase: string };   // for bug reports: where the player is in the case
  loading?(scene: 'case' | 'blackwater'): void;   // states gallery: preview a loading screen
};

const layer = document.createElement('div');
layer.id = 'menu'; layer.className = 'hidden';
document.body.appendChild(layer);
let H!: Hooks;
let user: User | null = null;
let onEsc: (() => void) | null = null;
let onTitle = true;                  // dialogs opened from the title screens sit over the dimmed key art, not over the room

export const isOpen = () => !layer.classList.contains('hidden');

// ---------------------------------------------------------------- saving
const SAVE_V = 1;                    // bump when the progress format changes; older saves are refused, not misread
type Save = { v: number; t: number; p: unknown };
const progressKey = () => `cc_progress_${user?.id ?? 'none'}`;
const prevKey = () => progressKey() + '_prev';
const PLAYING = 'cc_in_play';        // set while a case is open, so a closed tab can offer to resume
export const storageOK = (() => { try { localStorage.setItem('cc_t', '1'); localStorage.removeItem('cc_t'); return true; } catch { return false; } })();
const get = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } };
const del = (k: string) => { try { localStorage.removeItem(k); } catch { /* storage blocked */ } };

type Read = { save: Save | null; problem?: 'corrupt' | 'version' };
function readSave(key = progressKey()): Read {
  const raw = get(key);
  if (!raw) return { save: null };
  try {
    const s = JSON.parse(raw) as Save;
    if (!s || typeof s !== 'object' || !('p' in s)) return { save: null, problem: 'corrupt' };
    if ((s.v ?? 0) !== SAVE_V) return { save: null, problem: 'version' };
    return { save: s };
  } catch { return { save: null, problem: 'corrupt' }; }
}
function write(): 'ok' | 'full' | 'blocked' {
  if (!storageOK) return 'blocked';
  try { localStorage.setItem(progressKey(), JSON.stringify({ v: SAVE_V, t: Date.now(), p: H.getProgress() })); return 'ok'; }
  catch { return 'full'; }
}
function backup() { const raw = get(progressKey()); if (raw) try { localStorage.setItem(prevKey(), raw); } catch { /* best effort */ } }
const clearSave = () => { backup(); del(progressKey()); };

let lastJson = '', lastStory = '', warnedFull = false;
export function autosave() {
  if (!user || isOpen() || !storageOK) return;
  const p = H.getProgress() as Record<string, unknown>;
  const json = JSON.stringify(p);
  if (json === lastJson) return;                     // nothing new: no write, no indicator
  const story = JSON.stringify({ ...p, fox: 0 });    // walking alone is saved quietly; the icon is for evidence, statements and the like
  const first = !lastJson, meaningful = story !== lastStory; lastJson = json; lastStory = story;
  const r = write();
  if (r === 'ok' && !first && meaningful) saving();
  if (r === 'full' && !warnedFull) { warnedFull = true; H.hold(); onTitle = false; dialog(DLG.storageFull(() => { close(); H.start(); })); }
}
function saving() {                                  // autosave indicator, bottom-right: the kit's quill and save icons take turns, like writing
  const s = document.getElementById('saveind') as HTMLImageElement | null; if (!s) return;
  let f = 0; clearInterval((s as any)._a); (s as any)._a = setInterval(() => { s.src = (f++ % 2) ? '/ui/ui_icon_quill.png' : '/ui/ui_icon_save.png'; }, 260);
  s.classList.add('on'); clearTimeout((s as any)._h);
  (s as any)._h = setTimeout(() => { s.classList.remove('on'); clearInterval((s as any)._a); s.src = '/ui/ui_icon_save.png'; }, 1560);
}
const ago = (t: number) => { const m = Math.round((Date.now() - t) / 60000); return m < 1 ? 'just now' : m < 60 ? `${m} min ago` : m < 1440 ? `${Math.round(m / 60)} h ago` : `${Math.round(m / 1440)} d ago`; };

// ---------------------------------------------------------------- building blocks
// bare icon at half the menu scale, so it stays pixel-crisp inside the button art
const glyph = (name: string, big = false) => {
  const i = document.createElement('img'); i.className = big ? 'bi big' : 'bi'; i.alt = ''; i.src = `/ui/${name}.png`;
  i.onload = () => { i.style.width = `calc(var(--u) * ${i.naturalWidth * (big ? 2 : 1)}px)`; };
  return i;
};
type Kind = 'primary' | 'wide' | 'parchment' | 'destructive';
export const btn = (label: string, kind: Kind | string, on: () => void, opts: { disabled?: boolean; title?: string; icon?: string } = {}) => {
  const b = document.createElement('button');
  b.className = `kbtn ${kind}`; b.disabled = !!opts.disabled;
  if (opts.icon) b.appendChild(glyph(`ui_icon_${opts.icon}`));
  b.appendChild(Object.assign(document.createElement('span'), { textContent: label }));
  if (opts.title) b.title = opts.title;
  b.onclick = on;
  return b;
};
const icon = (name: string, label: string, on: () => void) => {
  const b = document.createElement('button');
  b.className = 'kicon'; b.setAttribute('aria-label', label); b.title = label;
  b.appendChild(glyph(name));
  b.onclick = on;
  return b;
};
export const el = (tag: string, cls: string, html = '') => { const e = document.createElement(tag); e.className = cls; e.innerHTML = html; return e; };
const esc = (s: string) => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]!));

function frame(kind: 'title' | 'overlay' | 'cover', ...children: HTMLElement[]) {
  const onCover = kind === 'cover'; if (onCover) kind = 'title';   // 'cover' = a panel centred over the dimmed key art
  if (kind === 'title' && !quiet) { Audio.music('title'); Audio.ambience(null); }   // title screens: the menu theme, no rain (end screens keep the ending music)
  layer.innerHTML = ''; layer.className = kind;
  const v = el('div', 'mview');
  children.forEach(c => v.appendChild(c));
  if (kind === 'title') {            // key art cover in the stone frame; the menu sits in the open space under the logo
    const cover = el('div', 'mcover' + (onCover ? ' dim' : ''), '<canvas width="427" height="240" aria-label="CASE CLOSED · Original 001 · The Thirteenth Page"></canvas>');
    animateCover(cover.querySelector('canvas') as HTMLCanvasElement);
    if (onCover) v.classList.add('mcenter');
    cover.appendChild(v);
    for (const sel of ['.mcorner', '.muser', '.mclose', '.mfile']) { const c = v.querySelector(sel); if (c) cover.appendChild(c); }   // corner items sit on the cover, not in the stack
    layer.appendChild(cover);
  } else { const back = el('div', 'mback' + (v.querySelector('.mbook') ? ' dim' : ''));   /* books: dimmed room; settings and dialogs: brick wall */ const x = v.querySelector('.mclose'); if (x) back.appendChild(x); layer.appendChild(back); layer.appendChild(v); }   // in-game popups: the brick backdrop replaces the room behind them
  fit(); snapPixels();
  (document.activeElement as HTMLElement | null)?.blur();      // no pre-selected button: focus appears only when the keyboard is used
}
const ctx = () => (onTitle ? 'cover' : 'overlay') as 'cover' | 'overlay';
let quiet = false;                   // true while the end screens are up: their dialogs reuse the cover without changing the music

// animated key art: base frame + transparent effect frames (art/gen_title_anim.py), 12 fps loop; still frame under reduced motion
let coverAnim = 0;
function animateCover(cv: HTMLCanvasElement) {
  cancelAnimationFrame(coverAnim);
  const g = cv.getContext('2d')!; g.imageSmoothingEnabled = false;
  const base = new Image(), fx = new Image();
  base.src = '/ui/title_anim/base.png'; fx.src = '/ui/title_anim/fx_sheet.png';
  if (H?.settings.reducedMotion) { base.onload = () => g.drawImage(base, 0, 0); return; }
  fetch('/ui/title_anim/anim.json').then(r => r.json()).then(a => {
    let t0 = 0;
    const tick = (t: number) => {
      if (!cv.isConnected) return;                              // stops when the menu changes
      if (!t0) t0 = t;
      const k = Math.floor(((t - t0) / 1000) * a.fps) % a.frames;
      if (base.complete) g.drawImage(base, 0, 0);
      if (fx.complete) g.drawImage(fx, (k % a.columns) * a.frameWidth, Math.floor(k / a.columns) * a.frameHeight, a.frameWidth, a.frameHeight, 0, 0, a.frameWidth, a.frameHeight);
      coverAnim = requestAnimationFrame(tick);
    };
    coverAnim = requestAnimationFrame(tick);
  });
}

// pixel art drawn in slices (border-image) shows hairline gaps when it lands on a fractional pixel: nudge panels, then buttons, onto whole pixels
export function snapPixels(root: ParentNode = document) {
  requestAnimationFrame(() => {
    for (const sel of ['.mpanel, .mcover, .mstate, #dlg .box, #dlg .plate', '.kbtn, .kicon, #choices .choice']) root.querySelectorAll<HTMLElement>(sel).forEach(e => {
      e.style.translate = '';
      const r = e.getBoundingClientRect(), fx = r.left - Math.round(r.left), fy = r.top - Math.round(r.top);
      if (Math.abs(fx) > 0.01 || Math.abs(fy) > 0.01) e.style.translate = `${-fx}px ${-fy}px`;
    });
  });
}
addEventListener('resize', () => snapPixels());
function fit() {                     // menu scale: 480x270 virtual canvas; cover scale: 427x240 art + 16 px stone frame, half-pixel steps
  let k = Math.max(1, Math.floor(Math.min(innerWidth / 480, innerHeight / 270) * 2) / 2);
  const sv = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--s')) || 0;   // in-game popups must fit inside the room view
  if (layer.className === 'overlay' && sv) k = Math.max(1, Math.min(k, Math.floor(sv * 1.3 * 2) / 2));
  const c = Math.max(1, Math.floor(Math.min((innerWidth - 24) / 459, (innerHeight - 24) / 272) * 4) / 4);
  document.documentElement.style.setProperty('--k', String(k));
  document.documentElement.style.setProperty('--c', String(c));
  const back = layer.querySelector('.mback') as HTMLElement | null, g = document.getElementById('game');   // backdrop sits exactly on the room view, inside the stone frame
  if (back && g) { const r = g.getBoundingClientRect(); Object.assign(back.style, { left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` }); }
}
addEventListener('resize', fit);

function corner() {                  // fullscreen, plus how-to-play and about on the title screens
  const row = el('div', 'mcorner');
  const draw = () => {
    row.innerHTML = '';
    row.append(
      icon('ui_icon_question', 'How to play', () => pages('how_to_play', startMenu)),
      icon('ui_icon_info', 'About', () => pages('about', startMenu)),
      icon(document.fullscreenElement ? 'ui_icon_fullscreen4_exit' : 'ui_icon_fullscreen4', document.fullscreenElement ? 'Exit fullscreen' : 'Fullscreen', () => toggleFullscreen()),
    );
    if (!user) row.firstElementChild!.remove(), row.firstElementChild!.remove();   // sign-in screen: fullscreen only
  };
  document.addEventListener('fullscreenchange', draw);
  draw();
  return row;
}
function toggleFullscreen(back?: () => void) {
  if (!document.fullscreenEnabled) {
    const ret = back ?? (() => { if (onTitle) startMenu(); else close(); });
    return dialog(DLG.fullscreenUnavailable(ret));
  }
  if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen().catch(() => {});
}

// ---------------------------------------------------------------- generic dialog (kit panel + kit buttons + kit icon)
type Btn = [label: string, kind: Kind, on: () => void, icon?: string];
type Dlg = { icon?: string; title: string; text: string; buttons: Btn[]; back?: () => void };
export function dialog(d: Dlg) {
  onEsc = d.back ?? null;
  const panel = el('div', 'mpanel mdlg');
  const head = el('div', 'mdhead');
  head.appendChild(el('h2', 'mtitle', esc(d.title)));
  panel.append(head, el('p', 'mlead', esc(d.text)));
  const row = el('div', 'mbtns');
  d.buttons.forEach(([l, k, on, ic]) => row.appendChild(btn(l, k === 'primary' ? 'wide' : k, on, { icon: ic })));   // ornate frame is only for the title menu
  panel.appendChild(row);
  frame(ctx(), panel);
}

// every dialog's words in one place (section 05 confirmations, section 04 save states, storage, account, device)
export const DLG = {
  newCase: (yes: () => void, no: () => void, hasSave: boolean): Dlg => ({ icon: 'folder', title: 'START A NEW INVESTIGATION?', text: hasSave ? 'This will overwrite your saved case.' : 'You are about to open the case.', buttons: [['START NEW', hasSave ? 'destructive' : 'primary', yes, 'tick'], ['CANCEL', 'wide', no, 'close']], back: no }),
  restart: (yes: () => void, no: () => void): Dlg => ({ icon: 'restart', title: 'RESTART THE INVESTIGATION?', text: 'All evidence and statements will be cleared.', buttons: [['RESTART', 'destructive', yes, 'restart'], ['CANCEL', 'wide', no, 'close']], back: no }),
  abandon: (yes: () => void, no: () => void): Dlg => ({ icon: 'warning', title: 'ABANDON THE INVESTIGATION?', text: 'The case stays unsolved and your progress is cleared.', buttons: [['ABANDON', 'destructive', yes, 'close'], ['CANCEL', 'wide', no, 'back']], back: no }),
  toTitle: (yes: () => void, no: () => void): Dlg => storageOK
    ? { icon: 'home', title: 'RETURN TO TITLE?', text: 'Your progress is saved automatically.', buttons: [['RETURN', 'primary', yes, 'home'], ['CANCEL', 'wide', no, 'close']], back: no }
    : { icon: 'warning', title: 'LEAVE WITHOUT SAVING?', text: 'This browser cannot save, so your progress will be lost.', buttons: [['LEAVE', 'destructive', yes, 'home'], ['STAY', 'wide', no, 'back']], back: no },
  finalTheory: (yes: () => void, no: () => void): Dlg => ({ icon: 'padlock', title: 'SUBMIT YOUR FINAL THEORY?', text: STORY.theory.confirm, buttons: [['SUBMIT', 'destructive', yes, 'tick'], ['CANCEL', 'wide', no, 'back']], back: no }),
  reveal: (yes: () => void, no: () => void): Dlg => ({ icon: 'warning', title: 'REVEAL THE SOLUTION?', text: 'Spoiler warning: this shows how the case ends.', buttons: [['REVEAL', 'destructive', yes, 'eye'], ['KEEP HIDDEN', 'wide', no, 'close']], back: no }),
  resetSettings: (yes: () => void, no: () => void): Dlg => ({ icon: 'settings', title: 'RESET SETTINGS?', text: 'All settings return to their defaults.', buttons: [['RESET', 'destructive', yes, 'restart'], ['CANCEL', 'wide', no, 'close']], back: no }),
  skip: (yes: () => void, no: () => void): Dlg => ({ icon: 'forward', title: 'SKIP THIS CUTSCENE?', text: 'The scene ends and play continues.', buttons: [['SKIP', 'primary', yes, 'forward'], ['KEEP WATCHING', 'wide', no, 'play']], back: no }),
  exit: (yes: () => void, no: () => void): Dlg => ({ icon: 'close', title: 'EXIT THE GAME?', text: 'Your progress is saved automatically.', buttons: [['EXIT', 'destructive', yes, 'close'], ['CANCEL', 'wide', no, 'back']], back: no }),
  deleteSave: (yes: () => void, no: () => void): Dlg => ({ icon: 'warning', title: 'DELETE SAVED CASE?', text: 'Your saved progress will be removed from this browser.', buttons: [['DELETE', 'destructive', yes, 'close'], ['CANCEL', 'wide', no, 'back']], back: no }),
  restore: (t: number, yes: () => void, no: () => void): Dlg => ({ icon: 'load', title: 'RESTORE PREVIOUS SAVE?', text: `Your case goes back to how it was ${ago(t)}. The current progress is replaced.`, buttons: [['RESTORE', 'primary', yes, 'load'], ['CANCEL', 'wide', no, 'close']], back: no }),
  resume: (t: number, yes: () => void, no: () => void): Dlg => ({ icon: 'clock', title: 'RESUME YOUR INVESTIGATION?', text: `You left in the middle of the case (${ago(t)}). Pick up where you stopped?`, buttons: [['RESUME', 'primary', yes, 'play'], ['NOT NOW', 'wide', no, 'back']], back: no }),
  corrupt: (fresh: () => void, back: () => void, restore?: () => void): Dlg => ({ icon: 'warning', title: 'SAVED CASE DAMAGED', text: 'Your saved case could not be read.', buttons: [...(restore ? [['RESTORE PREVIOUS', 'primary', restore, 'load'] as Btn] : []), ['START NEW', 'destructive', fresh, 'folder'], ['BACK', 'wide', back, 'back']], back }),
  version: (fresh: () => void, back: () => void): Dlg => ({ icon: 'warning', title: 'SAVE FROM AN OLDER VERSION', text: 'This saved case was made with an earlier build and cannot be loaded.', buttons: [['START NEW', 'destructive', fresh, 'folder'], ['BACK', 'wide', back, 'back']], back }),
  saved: (ok: () => void): Dlg => ({ icon: 'save', title: 'CASE SAVED', text: 'Your progress is saved in this browser.', buttons: [['OK', 'primary', ok, 'tick']], back: ok }),
  saveFailed: (retry: () => void, leave: () => void): Dlg => ({ icon: 'warning', title: 'COULD NOT SAVE', text: 'Your progress was not saved.', buttons: [['TRY AGAIN', 'primary', retry, 'restart'], ['LEAVE ANYWAY', 'destructive', leave, 'home']], back: retry }),
  storageBlocked: (ok: () => void): Dlg => ({ icon: 'warning', title: "PROGRESS WON'T BE SAVED", text: 'This browser is blocking storage, so your case cannot be saved.', buttons: [['CONTINUE ANYWAY', 'primary', ok, 'play']], back: ok }),
  storageFull: (ok: () => void): Dlg => ({ icon: 'warning', title: 'STORAGE FULL', text: 'There is no room left to save your case. Free up space in your browser to keep saving.', buttons: [['CONTINUE', 'primary', ok, 'play']], back: ok }),
  fullscreenPrompt: (yes: () => void, no: () => void): Dlg => ({ icon: 'fullscreen4', title: 'PLAY IN FULLSCREEN?', text: 'The case looks best with the whole screen.', buttons: [['FULLSCREEN', 'primary', yes, 'fullscreen4'], ['NOT NOW', 'wide', no, 'close']], back: no }),
  fullscreenUnavailable: (ok: () => void): Dlg => ({ icon: 'warning', title: 'FULLSCREEN UNAVAILABLE', text: 'This browser does not allow fullscreen here.', buttons: [['OK', 'primary', ok, 'tick']], back: ok }),
  contentWarning: (yes: () => void, no: () => void): Dlg => ({ icon: 'exclaim', title: 'CONTENT WARNING', text: page('content_warning').body, buttons: [['CONTINUE', 'primary', yes, 'play'], ['BACK', 'wide', no, 'back']], back: no }),
  alpha: (ok: () => void): Dlg => ({ icon: 'info', title: 'ALPHA BUILD', text: page('alpha').body, buttons: [['UNDERSTOOD', 'primary', ok, 'tick']], back: ok }),
  sessionExpired: (ok: () => void): Dlg => ({ icon: 'key', title: 'SESSION EXPIRED', text: 'Please sign in again to keep saving your progress.', buttons: [['SIGN IN', 'primary', ok, 'key']], back: ok }),
  cloudConflict: (local: () => void, cloud: () => void): Dlg => ({ icon: 'updown', title: 'TWO SAVED CASES FOUND', text: 'This browser and your account have different progress. Which one should be kept?', buttons: [["THIS BROWSER'S", 'primary', local, 'load'], ["ACCOUNT'S", 'wide', cloud, 'import']] }),
  signOut: (yes: () => void, no: () => void): Dlg => ({ icon: 'key', title: 'SIGN OUT?', text: 'Your saved case stays in this browser.', buttons: [['SIGN OUT', 'primary', yes, 'key'], ['CANCEL', 'wide', no, 'close']], back: no }),
  deleteAccount: (yes: () => void, no: () => void): Dlg => ({ icon: 'warning', title: 'DELETE YOUR ACCOUNT?', text: 'Your profile and saved cases will be permanently removed.', buttons: [['DELETE', 'destructive', yes, 'close'], ['CANCEL', 'wide', no, 'back']], back: no }),
};

// ---------------------------------------------------------------- screens
export function signIn() {
  onEsc = null; onTitle = true;
  const panel = el('div', 'mpanel mtitlemenu');
  panel.append(
    el('p', 'mlead', 'Sign in to keep your case progress.'),
    btn('SIGN IN WITH GOOGLE', 'primary', async () => { user = await auth.signInGoogle(); if (user) afterSignIn(); },
      { disabled: !auth.googleReady, title: auth.googleReady ? '' : 'Google sign-in is not connected yet', icon: 'google' }),
    btn('CONTINUE AS GUEST', 'wide', async () => { user = await auth.signInGuest(); afterSignIn(); }, { icon: 'play' }),
  );
  if (!auth.googleReady) panel.append(el('p', 'mnote', 'Google sign-in will be enabled once the project is connected.'));
  frame('title', panel, corner());
}
function afterSignIn() {             // one-time notices, then the start menu
  if (!storageOK) return dialog(DLG.storageBlocked(startMenu));
  if (!get('cc_seen_alpha')) { try { localStorage.setItem('cc_seen_alpha', '1'); } catch { /* */ } return dialog(DLG.alpha(startMenu)); }
  startMenu();
}

export function startMenu() {
  onEsc = null; onTitle = true; quiet = false; del(PLAYING);
  const r = readSave(), prev = readSave(prevKey()).save;
  const fresh = () => { clearSave(); H.reset(); begin(); };
  if (r.problem === 'corrupt') return dialog(DLG.corrupt(fresh, () => { del(progressKey()); startMenu(); }, prev ? () => { localStorage.setItem(progressKey(), get(prevKey())!); startMenu(); } : undefined));
  if (r.problem === 'version') return dialog(DLG.version(fresh, () => { backup(); del(progressKey()); startMenu(); }));
  const s = r.save;
  const panel = el('div', 'mpanel mtitlemenu');
  panel.append(
    btn(s ? 'CONTINUE CASE' : 'NEW CASE', 'primary', () => (s ? (H.setProgress(s.p), begin()) : caseSelect(false)), { icon: s ? 'play' : 'folder', title: s ? `Last saved ${ago(s.t)}` : '' }),
    ...(s ? [btn('NEW CASE', 'wide', () => caseSelect(true), { icon: 'folder' })] : []),
    btn('SETTINGS', 'wide', () => settings(startMenu), { icon: 'settings' }),
  );
  frame('title', panel, corner());
}
function caseSelect(hasSave: boolean) {   // section 22: Part I playable, Parts II and III upcoming. Kit buttons only (btn2 + kit icons)
  onEsc = startMenu;
  const panel = el('div', 'mpanel mcaselist');
  panel.appendChild(el('h2', 'mtitle', 'SELECT A CASE'));
  for (const c of STORY.cases.list as { id: string; title: string; subtitle: string; state: string }[]) {
    const open = c.state === 'open';
    const b = btn(c.subtitle.toUpperCase(), 'wide', () => newCase(hasSave), { icon: open ? 'folder' : 'padlock', disabled: !open, title: open ? c.title : `${c.title} · coming soon` });
    if (open && get('cc_solved_' + c.id)) { const st = document.createElement('img'); st.className = 'msoon msolved'; st.src = '/ui/stamp/seal_case_closed.png'; st.alt = 'Case closed'; b.appendChild(st); }   // a solved case carries the CASE CLOSED seal
    if (!open) { const st = document.createElement('img'); st.className = 'msoon'; st.src = '/ui/stamp/ui_stamp_coming_soon.png'; st.alt = 'Coming soon'; b.appendChild(st); }   // the user's wax seal, pressed onto the corner
    panel.appendChild(b);
  }
  panel.append(btn('BACK', 'wide', startMenu, { icon: 'back' }));
  frame('cover', panel);
}
function newCase(hasSave: boolean) {
  const go = () => {
    if (hasSave) clearSave(); H.reset();
    if (!get('cc_seen_warning')) return dialog(DLG.contentWarning(() => { try { localStorage.setItem('cc_seen_warning', '1'); } catch { /* */ } onboard(); }, startMenu));
    begin();
  };
  if (!hasSave) return go();
  dialog(DLG.newCase(go, startMenu, true));
}
function onboard() { controls(() => begin(), true); }     // first case: the controls card once, then play
function begin() {                   // enter the case; offer fullscreen once in a small window
  if (!document.fullscreenElement && document.fullscreenEnabled && !get('cc_asked_fs') && innerWidth < 1400) {
    try { localStorage.setItem('cc_asked_fs', '1'); } catch { /* */ }
    return dialog(DLG.fullscreenPrompt(() => { toggleFullscreen(); begin(); }, begin));
  }
  if (H.finalized()) { onTitle = false; return H.showEnding(); }   // investigation finalized: restart or solution reveal only
  onTitle = false; lastJson = JSON.stringify(H.getProgress()); lastStory = JSON.stringify({ ...(H.getProgress() as Record<string, unknown>), fox: 0 });
  try { localStorage.setItem(PLAYING, '1'); } catch { /* */ }
  H.start();
}

export function settings(back: () => void) {
  onEsc = () => { if (dirty) H.toast('SETTINGS SAVED', '/ui/ui_icon_tick.png'); dirty = false; back(); };
  const S = H.settings;
  const panel = el('div', 'mpanel msettings');
  const row = (label: string, ctl: HTMLElement) => { const r = el('div', 'mrow'); r.append(el('span', '', label), ctl); return r; };
  const set = (f: () => void) => () => { f(); dirty = true; H.saveSettings(); document.documentElement.classList.toggle('rm', S.reducedMotion); document.documentElement.classList.toggle('lt', S.largeText); settings(back); };
  const toggle = (k: 'music' | 'sound' | 'subtitles', on: string, off: string) => icon(S[k] ? on : off, `${k} ${S[k] ? 'on' : 'off'}`, set(() => (S[k] = !S[k])));
  const check = (k: 'reducedMotion' | 'largeText', label: string) => icon(S[k] ? 'ui_icon_tick' : 'ui_icon_close', `${label} ${S[k] ? 'on' : 'off'}`, set(() => (S[k] = !S[k])));
  const speed = el('div', 'mpips');
  for (let i = 1; i <= 5; i++) {
    const p = el('button', `kicon kpip${i <= S.textSpeed ? ' on' : ''}`, String(i)); p.onclick = set(() => (S.textSpeed = i));   // same square as the music / sound toggles
    p.setAttribute('aria-label', `Text speed ${i}`); speed.appendChild(p);
  }
  // volume slider: the kit's scroll track (as on the loading bar), gold groove fill, scroll handle as the knob
  const vol = (k: 'musicVol' | 'soundVol') => {
    const sl = el('button', 'kslider', '<span class="kfill"></span><span class="kknob"></span>') as HTMLButtonElement;
    sl.setAttribute('role', 'slider'); sl.setAttribute('aria-label', k === 'musicVol' ? 'Music volume' : 'Sound volume');
    sl.setAttribute('aria-valuemin', '0'); sl.setAttribute('aria-valuemax', '100');
    const show = () => { const v = S[k]; (sl.querySelector('.kfill') as HTMLElement).style.width = `${v * 100}%`; (sl.querySelector('.kknob') as HTMLElement).style.left = `${v * 100}%`; sl.setAttribute('aria-valuenow', String(Math.round(v * 100))); };
    const to = (v: number) => { S[k] = Math.round(Math.max(0, Math.min(1, v)) * 20) / 20; dirty = true; show(); H.saveSettings(); };
    const at = (e: PointerEvent) => { const r = sl.getBoundingClientRect(), pad = r.height * 0.7; to((e.clientX - r.left - pad) / (r.width - pad * 2)); };
    sl.onpointerdown = e => { sl.setPointerCapture(e.pointerId); at(e); sl.onpointermove = at; };
    sl.onpointerup = () => { sl.onpointermove = null; };
    sl.onclick = e => e.preventDefault();
    (sl as any).nudge = (d: number) => to(S[k] + d * 0.1);           // arrow keys (see the menu key handler)
    show();
    return sl;
  };
  const here = () => settings(back);
  const s = readSave().save, prev = readSave(prevKey()).save;
  // quiet ink links for the rare actions, instead of a row of big buttons
  const link = (label: string, on: () => void, danger = false) => { const a = el('button', 'mlink' + (danger ? ' danger' : ''), label); a.onclick = on; return a; };
  const links = el('div', 'mlinks' + (onTitle ? '' : ' mrule'));
  links.append(link('Reset settings', () => dialog(DLG.resetSettings(() => { Object.assign(S, H.defaults); dirty = true; H.saveSettings(); document.documentElement.classList.remove('rm', 'lt'); here(); }, here))));
  if (onTitle && prev) links.append(link('Restore previous save', () => dialog(DLG.restore(prev.t, () => { localStorage.setItem(progressKey(), get(prevKey())!); del(prevKey()); H.toast('SAVE RESTORED', '/ui/ui_icon_load.png'); here(); }, here))));
  if (onTitle && s) links.append(link('Delete saved case', () => dialog(DLG.deleteSave(() => { clearSave(); H.toast('SAVED CASE DELETED', '/ui/ui_icon_close.png'); here(); }, here)), true));
  // account: who is signed in, with small kit buttons (sign out / delete for Google accounts, sign in for guests); title screen only
  const account = el('div', 'maccount');
  const who = el('div', 'mwho');
  who.append(el('span', 'mlabel', 'ACCOUNT'), el('span', 'mname', user?.provider === 'google' ? `${esc(user.name)} <i>· Google account</i>` : '<i>Playing as guest</i>'));
  const acts = el('div', 'macts');
  const small = (label: string, kind: string, on: () => void) => { const b = btn(label, kind, on); b.classList.add('ksmall'); return b; };
  const out = async () => { if (storageOK && !onTitle) write(); await auth.signOut(); user = null; signIn(); };
  if (user?.provider === 'google') {
    acts.append(small('SIGN OUT', 'wide', () => dialog(DLG.signOut(out, here))), small('DELETE', 'destructive', () => dialog(DLG.deleteAccount(async () => {
      const keys = [progressKey(), prevKey()];
      if (!(await auth.deleteAccount())) { H.toast('ACCOUNT NOT DELETED · TRY AGAIN', '/ui/ui_icon_warning.png'); return here(); }
      keys.forEach(del); user = null; H.toast('ACCOUNT DELETED', '/ui/ui_icon_close.png'); signIn();
    }, here))));
  } else acts.append(small('SIGN IN', 'wide', out));
  account.append(who, acts);
  const grid = el('div', 'msgrid');
  grid.append(
    row('MUSIC', toggle('music', 'ui_icon_music', 'ui_icon_music_off')),
    row('SOUND', toggle('sound', 'ui_icon_sound', 'ui_icon_mute')),
    row('SUBTITLES', toggle('subtitles', 'ui_icon_speech', 'ui_icon_speech_off')),
    row('FULLSCREEN', icon(document.fullscreenElement ? 'ui_icon_fullscreen4_exit' : 'ui_icon_fullscreen4', 'Fullscreen', () => { toggleFullscreen(here); setTimeout(() => { if (document.fullscreenEnabled) here(); }, 200); })),
    row('REDUCED MOTION', check('reducedMotion', 'Reduced motion')),
    row('LARGE TEXT', check('largeText', 'Large text')),
  );
  panel.append(
    el('h2', 'mtitle', 'SETTINGS'),
    grid,
    row('MUSIC VOLUME', vol('musicVol')),
    row('SOUND VOLUME', vol('soundVol')),
    row('TEXT SPEED', speed),
    ...(onTitle ? [account] : []),
    links,
    btn('BACK', 'wide', () => onEsc!(), { icon: 'back' }),
  );
  frame(ctx(), panel);
  alignSettings(panel);
}
// the sliders and text-speed buttons start where the left column's icon boxes start (Music, Subtitles) and run to the edge
function alignSettings(panel: HTMLElement) {
  const fitRows = () => {
    const ic = panel.querySelector('.msgrid .kicon'); if (!ic || !panel.isConnected) return;
    // the panel can size itself to these rows (in game, with no account row), so one row's width moves the edge
    // the next row measures from: repeat until every row starts exactly at the icon column
    for (let pass = 0; pass < 4; pass++) {
      let moved = false;
      const left = ic.getBoundingClientRect().left;
      panel.querySelectorAll<HTMLElement>('.kslider, .mpips').forEach(c => {
        const off = c.getBoundingClientRect().left - left;
        if (Math.abs(off) <= 0.5 && c.style.width) return;
        const w = c.style.width ? parseFloat(c.style.width) + off : c.parentElement!.getBoundingClientRect().right - left;
        c.style.width = `${Math.round(w)}px`; moved = true;
      });
      if (!moved) break;
    }
    snapPixels(panel);
  };
  requestAnimationFrame(fitRows);
  const onResize = () => { if (!panel.isConnected) return removeEventListener('resize', onResize); requestAnimationFrame(fitRows); };
  addEventListener('resize', onResize);
}
let dirty = false;

export function pause() {
  onEsc = resume; onTitle = false;
  const panel = el('div', 'mpanel');
  panel.append(
    el('h2', 'mtitle', 'PAUSED'),
    btn('RESUME', 'wide', resume, { icon: 'play' }),
    btn('SETTINGS', 'wide', () => settings(pause), { icon: 'settings' }),
    btn('CONTROLS', 'wide', () => controls(pause), { icon: 'key' }),
    btn('FINAL THEORY', 'wide', () => H.theory.open(), { icon: H.theory.available() ? 'quill' : 'padlock', disabled: !H.theory.available(), title: H.theory.available() ? '' : 'Available after the body is found' }),
    btn('RESTART CASE', 'destructive', () => dialog(DLG.restart(() => { clearSave(); H.reset(); begin(); }, pause)), { icon: 'restart' }),
    btn('QUIT TO MENU', 'destructive', () => dialog(DLG.toTitle(quitToTitle, pause)), { icon: 'home' }),
  );
  frame('overlay', panel);
}
const resume = () => { close(); H.start(); };
function quitToTitle() {
  if (!storageOK) return startMenu();
  const r = write();
  if (r !== 'ok') return dialog(DLG.saveFailed(quitToTitle, startMenu));
  H.toast('CASE SAVED', '/ui/ui_icon_save.png'); startMenu();
}

// keyboard controls card (key-caps drawn with the kit's key prompt)
export function controls(back: () => void, first = false) {
  onEsc = back;
  const k = (...keys: string[]) => keys.map(x => `<b class="kcap${x.length > 1 ? ' w' : ''}">${x}</b>`).join('');
  const rows: [string, string][] = [
    [k('↑', '←', '↓', '→') + '<i>or</i>' + k('W', 'A', 'S', 'D'), 'WALK'],
    [k('SHIFT') + '<i>+</i>' + k('↑', '←', '↓', '→'), 'WALK FASTER'],
    [k('E'), 'INTERACT · EXAMINE · TALK'],
    [k('SPACE') + '<i>or</i>' + k('E'), 'CONTINUE DIALOGUE'],
    [k('N') + '<i>or</i>' + k('TAB'), 'NOTEBOOK'],
    [k('ESC'), 'PAUSE · BACK'],
  ];
  const panel = el('div', 'mpanel wide mkeys');
  panel.append(el('h2', 'mtitle', first ? 'BEFORE YOU START' : 'CONTROLS'));
  for (const [keys, what] of rows) { const r = el('div', 'mrow'); r.append(el('span', 'kkeys', keys), el('span', '', what)); panel.appendChild(r); }
  panel.append(btn(first ? 'START THE CASE' : 'BACK', 'wide', back, { icon: first ? 'play' : 'back' }));
  frame(ctx(), panel);
}

// ---------------------------------------------------------------- info pages (game/pages/*.md) in the notebook
const PAGES = import.meta.glob('../pages/*.md', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;
function page(key: string) {
  const raw = PAGES[`../pages/${key}.md`] ?? '';
  const title = raw.match(/^# (.+)$/m)?.[1] ?? key;
  const body = raw.replace(/^# .+$/m, '').trim();
  return { title, body: body.replace(/^#+ |^- /gm, '').replace(/\n+/g, ' ').trim(), html: md(body) };
}
function md(src: string): string {           // headings, bullet lists, paragraphs: all the pages need
  return src.split(/\n{2,}/).map((b): string => {
    if (b.startsWith('## ')) { const [h, ...rest] = b.split('\n'); return `<h4>${esc(h.slice(3))}</h4>` + (rest.length ? md(rest.join('\n')) : ''); }
    if (b.split('\n').every(l => l.startsWith('- '))) return `<ul>${b.split('\n').map(l => `<li>${esc(l.slice(2))}</li>`).join('')}</ul>`;
    return `<p>${esc(b).replace(/\n/g, '<br>')}</p>`;
  }).join('');
}
const NAV: [string, string][] = [['how_to_play', 'HOW TO PLAY'], ['about', 'ABOUT'], ['credits', 'CREDITS'], ['changelog', 'CHANGELOG'], ['privacy', 'PRIVACY'], ['terms', 'TERMS'], ['bug', 'REPORT A BUG'], ['feedback', 'FEEDBACK']];
// how=open: the book opens then a page turns (first time); how=turn: switching section turns a page
export function pages(key: string, back: () => void, how: 'open' | 'turn' = 'open') {
  onEsc = back;
  const book = el('div', 'mbook');
  const nav = el('div', 'mpage l');
  nav.appendChild(el('h3', '', 'CASE CLOSED'));
  for (const [k, label] of NAV) {
    const a = el('button', 'mnav' + (k === key ? ' on' : ''), label); a.onclick = () => { if (k !== key) pages(k, back, 'turn'); }; nav.appendChild(a);
  }
  const right = el('div', 'mpage r');
  if (key === 'bug' || key === 'feedback') {   // sent to the project's Firestore; copied to the clipboard if sending fails
    const bug = key === 'bug';
    right.innerHTML = `<h3>${bug ? 'REPORT A BUG' : 'FEEDBACK'}</h3><p>${bug ? 'What happened, and what were you doing just before?' : 'What did you enjoy, and what would you change?'}</p>`;
    const ta = document.createElement('textarea'); ta.className = 'mtext'; ta.rows = 5; ta.maxLength = 2000; ta.setAttribute('aria-label', bug ? 'Bug report' : 'Feedback');
    ta.addEventListener('keydown', e => e.stopPropagation());   // typing is not game input
    const note = el('p', 'mnote', bug ? 'Sent with the room you are in and your browser, so it can be reproduced.' : 'Thank you for helping shape the case.');
    const send = btn('SEND', 'parchment', async () => {
      const text = ta.value.trim(); if (!text) { ta.focus(); return; }
      send.disabled = true; note.textContent = 'Sending…';
      const w = H.where?.() ?? { room: '', phase: '' };
      const ok = await sendReport({ kind: bug ? 'bug' : 'feedback', text, uid: user?.provider === 'google' ? user.id : null, room: w.room, phase: w.phase });
      if (ok) { ta.value = ''; note.textContent = 'Sent. Thank you!'; H.toast(bug ? 'BUG REPORT SENT · THANK YOU' : 'FEEDBACK SENT · THANK YOU', '/ui/ui_icon_tick.png'); }
      else {                                          // offline or not set up: keep it, and hand it over by clipboard
        const copy = `${bug ? 'BUG' : 'FEEDBACK'} · CASE CLOSED alpha\n${text}\n\n${w.room} · ${w.phase}\n${navigator.userAgent}\n${innerWidth}x${innerHeight}`;
        try { await navigator.clipboard.writeText(copy); note.textContent = "Couldn't send right now, so it was copied to your clipboard."; } catch { note.textContent = "Couldn't send right now. Please try again later."; }
      }
      send.disabled = false;
    }, { icon: 'export', disabled: !reportsReady });
    right.append(ta, send, note);
  } else { const p = page(key); right.innerHTML = `<h3>${esc(p.title.toUpperCase())}</h3>${p.html}`; }
  // long text flows onto pages (CSS columns) and is turned with the page-curl corners, no scrollbar
  const flow = el('div', 'mflow'); flow.append(...Array.from(right.childNodes)); right.appendChild(flow);
  const prev = el('button', 'mturn prev'), next = el('button', 'mturn next'), count = el('span', 'mcount');
  prev.setAttribute('aria-label', 'Previous page'); next.setAttribute('aria-label', 'Next page');
  const shut = () => closeBook(book, H.settings.reducedMotion, back);   // closing plays the opening in reverse
  onEsc = shut;
  const x = btn('CLOSE', 'wide', shut); x.classList.add('mclose');
  book.append(nav, right, prev, count, next, x);
  frame(ctx(), book);
  const reduced = H.settings.reducedMotion;
  if (how === 'open') openBook(book, reduced); else if (how === 'turn') turnPage(book, 1, reduced, () => {}); else restBook(book);
  let at = 0;
  const lay = () => {
    const w = flow.clientWidth, gap = parseFloat(getComputedStyle(flow).columnGap) || 0;
    flow.style.columnWidth = `${w}px`;
    const n = Math.max(1, Math.round((flow.scrollWidth + gap) / (w + gap)));
    at = Math.min(at, n - 1); flow.scrollLeft = at * (w + gap);
    prev.classList.toggle('off', at === 0); next.classList.toggle('off', at >= n - 1);
    count.textContent = n > 1 ? `${at + 1} / ${n}` : '';
  };
  // page turn: the kit's 8-frame animation; the text changes when the page is halfway over
  let busy = false;
  const turn = (d: 1 | -1) => {
    if (busy || book.classList.contains('opening')) return;
    busy = true; turnPage(book, d, H.settings.reducedMotion, () => { at += d; lay(); }, () => { busy = false; });
  };
  prev.onclick = () => turn(-1);
  next.onclick = () => turn(1);
  new ResizeObserver(lay).observe(flow);
  document.fonts?.ready.then(lay);
}

// ---------------------------------------------------------------- loading skeleton (shown until sign-in state is known)
function skeleton() {
  const panel = el('div', 'mpanel');
  panel.append(el('div', 'kskel big'), el('div', 'kskel'), el('div', 'kskel'));
  frame('title', panel);
}

// ---------------------------------------------------------------- full-screen states with the user's scene art (assets/3-screens-)
// notfound: a path that is not the game (404) · closed: server error, maintenance, timeout, crash · offline: connection lost
type StateKind = 'notfound' | 'closed' | 'offline' | 'broken';
const STATES: Record<StateKind, { title: string; text: string; sound: string; vol: number; rain: number; button: [string, string] }> = {
  notfound: { title: 'WRONG DOOR', text: 'This door doesn’t lead anywhere. Even the best detectives take a wrong turn.', sound: 'state_notfound', vol: 0.9, rain: 0.12, button: ['BACK TO THE ENTRANCE', 'back'] },
  closed: { title: 'ARCHIVE CLOSED', text: 'Something went wrong on our side. The lights will be back on shortly.', sound: 'state_closed', vol: 0.9, rain: 0.22, button: ['TRY AGAIN', 'load'] },
  broken: { title: 'PROJECTOR JAMMED', text: 'Some case files didn’t load, or this browser can’t run the game.', sound: 'state_broken', vol: 0.8, rain: 0, button: ['RELOAD', 'load'] },
  offline: { title: 'LINE CUT', text: 'The connection dropped. Your case is safe here, and you can keep investigating offline.', sound: 'state_offline', vol: 0.6, rain: 0.1, button: ['CONTINUE OFFLINE', 'forward'] },
};
export let stateShown: StateKind | null = null;
export function stateScreen(kind: StateKind, action?: () => void) {
  const st = STATES[kind]; stateShown = kind;
  const done = action ?? (kind === 'notfound' ? () => { location.href = '/'; } : kind === 'closed' || kind === 'broken' ? () => location.reload() : () => closeState());
  onEsc = kind === 'offline' ? done : null; onTitle = false;
  layer.innerHTML = ''; layer.className = 'state';
  const scene = el('div', 'mstate ' + kind); scene.style.backgroundImage = `url(/ui/state_${kind}.webp)`;
  const cap = el('div', 'mpanel scap');
  cap.append(el('h2', 'mtitle', st.title), el('p', 'stext', st.text), btn(st.button[0], 'wide', done, { icon: st.button[1] }));
  scene.appendChild(cap); layer.appendChild(scene);
  Audio.music(null); Audio.ambience('rain', st.rain);
  setTimeout(() => Audio.sfx(st.sound, { vol: st.vol, spread: 0 }), 200);   // each scene has its own sound
  fit();
}
export function closeState() { if (!stateShown) return; stateShown = null; close(); }

// ---------------------------------------------------------------- rotate / screen too small: brick wall + kit panel over everything, lifts on its own
const DEVICE = {
  rotate: { title: 'TURN YOUR PHONE', text: 'The case reads best sideways. Turn your device to landscape to continue.' },
  small: { title: 'SCREEN TOO SMALL', text: 'Make the window a little bigger to see the whole room.' },
};
let deviceForced: 'rotate' | 'small' | null = null;
export function deviceCheck() {
  const portrait = innerHeight > innerWidth && (matchMedia('(pointer: coarse)').matches || innerWidth < 800);
  const small = innerWidth < 790 || innerHeight < 320;                     // the room needs 744 x 272 plus its stone frame at 1x
  const want = deviceForced ?? (portrait ? 'rotate' : small ? 'small' : null);
  let box = document.getElementById('device');
  if (!want) { box?.remove(); return; }
  if (!box) { box = el('div', ''); box.id = 'device'; document.body.appendChild(box); }
  box.innerHTML = '';
  const p = el('div', 'dpanel'); p.append(el('h2', 'dtitle', DEVICE[want].title), el('p', 'dtext', DEVICE[want].text));
  box.appendChild(p);
}
addEventListener('resize', deviceCheck); addEventListener('orientationchange', () => setTimeout(deviceCheck, 200));

// ---------------------------------------------------------------- /?states : every state in one list, for review
export function gallery() {
  onEsc = null; onTitle = false;
  const back = gallery, ok = () => gallery();
  const G: [string, [string, () => void][]][] = [
    ['CONFIRMATIONS', [['New investigation', () => dialog(DLG.newCase(ok, back, true))], ['Restart', () => dialog(DLG.restart(ok, back))], ['Abandon', () => dialog(DLG.abandon(ok, back))], ['Return to title', () => dialog(DLG.toTitle(ok, back))], ['Final theory', () => dialog(DLG.finalTheory(ok, back))], ['Reveal solution', () => dialog(DLG.reveal(ok, back))], ['Reset settings', () => dialog(DLG.resetSettings(ok, back))], ['Skip cutscene', () => dialog(DLG.skip(ok, back))], ['Exit game', () => dialog(DLG.exit(ok, back))]]],
    ['SAVE & RECOVERY', [['Saved', () => dialog(DLG.saved(ok))], ['Autosave icon', () => { close(); saving(); setTimeout(gallery, 1600); }], ['Save failed', () => dialog(DLG.saveFailed(ok, ok))], ['Damaged save', () => dialog(DLG.corrupt(ok, back, ok))], ['Old version', () => dialog(DLG.version(ok, back))], ['Storage blocked', () => dialog(DLG.storageBlocked(ok))], ['Storage full', () => dialog(DLG.storageFull(ok))], ['Leave unsaved', () => dialog({ ...DLG.toTitle(ok, back), ...{ icon: 'warning', title: 'LEAVE WITHOUT SAVING?', text: 'This browser cannot save, so your progress will be lost.' } })], ['Delete save', () => dialog(DLG.deleteSave(ok, back))], ['Restore save', () => dialog(DLG.restore(Date.now() - 36e5, ok, back))], ['Resume', () => dialog(DLG.resume(Date.now() - 9e5, ok, back))]]],
    ['DEVICE & ACCOUNT', [['Fullscreen prompt', () => dialog(DLG.fullscreenPrompt(ok, back))], ['Fullscreen off', () => dialog(DLG.fullscreenUnavailable(ok))], ['Controls', () => controls(back)], ['Onboarding', () => controls(back, true)], ['Settings', () => settings(back)], ['Session expired', () => dialog(DLG.sessionExpired(ok))], ['Cloud conflict', () => dialog(DLG.cloudConflict(ok, ok))], ['Sign out', () => dialog(DLG.signOut(ok, back))], ['Delete account', () => dialog(DLG.deleteAccount(ok, back))]]],
    ['INFO', [['Alpha notice', () => dialog(DLG.alpha(ok))], ['Content warning', () => dialog(DLG.contentWarning(ok, back))], ...NAV.map(([k, l]) => [l.charAt(0) + l.slice(1).toLowerCase(), () => pages(k, back)] as [string, () => void]), ['Loading skeleton', () => { skeleton(); setTimeout(gallery, 2000); }]]],
    ['FULL-SCREEN STATES', [['Rotate phone', () => { deviceForced = 'rotate'; deviceCheck(); setTimeout(() => { deviceForced = null; deviceCheck(); }, 3500); }], ['Screen too small', () => { deviceForced = 'small'; deviceCheck(); setTimeout(() => { deviceForced = null; deviceCheck(); }, 3500); }], ['404 · Wrong door', () => stateScreen('notfound', back)], ['Server error · Archive closed', () => stateScreen('closed', back)], ['Offline · Line cut', () => stateScreen('offline', back)], ['Files failed · Projector', () => stateScreen('broken', back)], ['Loading · Case file', () => { close(); H.loading?.('case'); }], ['Loading · Blackwater', () => { close(); H.loading?.('blackwater'); }]]],
    ['TOASTS', [['Evidence', () => H.toast('EVIDENCE ADDED: APPOINTMENT NOTE', '/evidence/ev_page.png')], ['Statement', () => H.toast('STATEMENT ADDED TO NOTEBOOK', '/ui/ui_icon_speech.png')], ['Settings saved', () => H.toast('SETTINGS SAVED', '/ui/ui_icon_tick.png')], ['Offline', () => H.toast('CONNECTION LOST', '/ui/ui_icon_warning.png')], ['Online', () => H.toast('CONNECTION RESTORED', '/ui/ui_icon_tick.png')], ['Save restored', () => H.toast('SAVE RESTORED', '/ui/ui_icon_load.png')], ['Update', () => H.toast('UPDATE AVAILABLE · RELOAD TO PLAY IT', '/ui/ui_icon_import.png')], ['Unavailable', () => H.toast('NOTHING TO DO HERE YET', '/ui/ui_icon_exclaim.png')], ['Door locked', () => H.toast('THIS WAY IS NOT OPEN YET', '/ui/ui_icon_padlock.png')], ["Rowan's request", () => H.toast('YOU NEED MORE EVIDENCE FIRST', '/ui/ui_icon_question.png')]]],
  ];
  const panel = el('div', 'mpanel wide mgallery');
  panel.appendChild(el('h2', 'mtitle', 'ALL STATES'));
  for (const [sec, items] of G) {
    panel.appendChild(el('h4', 'msec', sec));
    const grid = el('div', 'mgrid');
    items.forEach(([l, f]) => grid.appendChild(btn(l.toUpperCase(), 'parchment', f)));
    panel.appendChild(grid);
  }
  frame('overlay', panel);
}

// ---------------------------------------------------------------- end screen (section 18)
// the key art, the ending stamped under the logo, and the case file on the right: what was found, then restart / solution / title, and the credit
export type EndInfo = {
  ending: 'A' | 'B' | 'C'; title: string; text?: string;
  stats: { evidence: number; evidenceTotal: number; statements: number; suspects: number; suspectsTotal: number };
  restart(): void; reveal(): void; toTitle(): void;
};
export function endScreen(o: EndInfo) {
  onEsc = null; onTitle = true; quiet = true;
  const stamp = el('img', 'mstamp e' + o.ending) as HTMLImageElement;   // the user's seal for this ending: CASE CLOSED (B), THE BURIED TRUTH (C), CASE UNRESOLVED (A)
  stamp.src = `/ui/stamp/seal_ending_${o.ending.toLowerCase()}.png`; stamp.alt = `Ending ${o.ending}: ${o.title}`;
  if (o.ending !== 'A') { const id = (STORY.cases.list as { id: string; state: string }[]).find(c => c.state === 'open')?.id; if (id) try { localStorage.setItem('cc_solved_' + id, o.ending); } catch { /* storage blocked */ } }   // remembered for the case-select seal
  const file = el('div', 'mfile');
  const row = (label: string, value: string) => el('p', 'frow', `<span>${label}</span><b>${value}</b>`);
  const t = o.stats;
  file.append(
    el('h2', 'ftitle', 'CASE FILE'),
    row('Evidence found', `${t.evidence} / ${t.evidenceTotal}`),
    row('Statements recorded', String(t.statements)),
    row('Suspects questioned', `${t.suspects} / ${t.suspectsTotal}`),
  );
  if (o.text) file.append(el('p', 'fnote', esc(o.text)));
  if (o.ending === 'A') file.append(el('p', 'fnote fhint', 'The case can still be closed. Restart, follow the evidence and build a theory it supports.'));
  file.append(
    btn('RESTART', 'wide', o.restart, { icon: 'restart' }),
    btn('REVEAL SOLUTION', 'wide', o.reveal, { icon: 'eye' }),
    btn('RETURN TO TITLE', 'wide', o.toTitle, { icon: 'home' }),
    el('p', 'fcred', '<small>BUILT BY</small><span>Sourish &amp; Suhas</span>'),
  );
  frame('title', stamp, file);
  layer.querySelector('.mview')?.classList.add('mendv');
  if (!H.settings.reducedMotion) setTimeout(() => Audio.sfx('book_close', { vol: 0.9, spread: 0 }), 430);   // the stamp lands
}
// the solution, on the dimmed key art like the title-screen dialogs
export function solution(text: string, back: () => void) {
  onEsc = back; onTitle = true; quiet = true;
  const panel = el('div', 'mpanel msolution');
  panel.append(el('h2', 'mtitle', 'SOLUTION'), el('p', 'mlead', esc(text)), btn('BACK', 'wide', back, { icon: 'back' }));
  frame('cover', panel);
}

// generic in-game sheet (final theory): kit panel over the brick wall
export function sheet(cls: string, nodes: HTMLElement[], back: (() => void) | null) {
  onEsc = back; onTitle = false;
  const panel = el('div', 'mpanel ' + cls); panel.append(...nodes);
  frame('overlay', panel);
}

export function close() { layer.className = 'hidden'; layer.innerHTML = ''; onEsc = null; quiet = false; }

// keyboard: arrows move focus, Enter/Space press, Esc goes back (the game captures these keys, so handle them here)
addEventListener('keydown', e => {
  if (!isOpen()) return;
  if ((e.target as HTMLElement).tagName === 'TEXTAREA') return;
  const items = Array.from(layer.querySelectorAll("button:not(:disabled)")) as HTMLElement[];
  const i = items.indexOf(document.activeElement as HTMLElement);
  if (e.key === 'Escape') { if (onEsc) { e.preventDefault(); onEsc(); } }
  else if ((e.key === 'ArrowLeft' || e.key === 'ArrowRight') && (document.activeElement as any)?.nudge) (document.activeElement as any).nudge(e.key === 'ArrowRight' ? 1 : -1);
  else if (['ArrowDown', 'ArrowRight', 'ArrowUp', 'ArrowLeft'].includes(e.key)) {
    const d = e.key === 'ArrowDown' || e.key === 'ArrowRight' ? 1 : -1;
    (i < 0 ? items[0] : items[(i + d + items.length) % items.length])?.focus();   // first key press selects the first button
  } else if (e.key === 'Enter' || e.key === ' ') { if (i < 0) items[0]?.focus(); else (document.activeElement as HTMLElement).click(); }
  else return;
  e.preventDefault(); e.stopPropagation();
}, true);

export function init(h: Hooks) {
  H = h; fit();
  document.documentElement.classList.toggle('rm', H.settings.reducedMotion);
  document.documentElement.classList.toggle('lt', H.settings.largeText);
  skeleton();
  const q = import.meta.env.DEV ? new URLSearchParams(location.search) : new URLSearchParams(), st = q.get('state') as StateKind | null;   // screen previews: dev server only
  if ((st as string) === 'rotate' || (st as string) === 'small') { deviceForced = st as unknown as 'rotate' | 'small'; deviceCheck(); }   // /?state=rotate | small : preview the device notice
  else deviceCheck();
  if (st && st in STATES) return stateScreen(st, () => { location.href = '/?states'; });   // /?state=notfound | closed | offline : preview one screen
  if (!['/', '/index.html'].includes(location.pathname)) return stateScreen('notfound');   // any other path: the wrong door
  if (q.has('states')) return void auth.current().then(u => { user = u ?? { id: 'guest', name: 'Guest', provider: 'guest' }; gallery(); });
  auth.current().then(u => {
    user = u;
    if (!u) return signIn();
    const r = readSave();
    if (get(PLAYING) && r.save) return dialog(DLG.resume(r.save.t, () => { H.setProgress(r.save!.p); begin(); }, startMenu));   // the tab closed mid-case
    startMenu();
  });
}
