// The UI kit's notebook animations, shared by every book (in-game notebook, info pages):
//   opening: 8 frames, cover swings open around the spine (assets/ui/ui_nb_open_sheet.png)
//   page turn: 8 frames, right page flips over the spine (assets/ui/ui_nb_turn_sheet.png); frame 0 is the resting book
// Both sheets are aligned on the spine pivot (art/out/reference_blocks hinge points), so the hand-off has no jump.
import * as Audio from './audio';
const STEP = 70;                     // ms per frame (~14 fps)
const SMALL = 0.8;                   // book scale while the cover is moving

function layers(book: HTMLElement) {
  let turn = book.querySelector(':scope > .bturn') as HTMLElement | null;
  let open = book.querySelector(':scope > .bopen') as HTMLElement | null;
  if (!turn) { turn = document.createElement('div'); turn.className = 'bturn'; book.prepend(turn); }
  if (!open) { open = document.createElement('div'); open.className = 'bopen'; book.prepend(open); }
  return { turn, open };
}
const frame = (el: HTMLElement, f: number) => { el.style.backgroundPositionX = `${(f * 100) / 7}%`; };
const run = (el: HTMLElement, seq: number[], each: (i: number) => void, done: () => void) =>
  seq.forEach((f, i) => setTimeout(() => { frame(el, f); each(i); if (i === seq.length - 1) setTimeout(done, STEP); }, i * STEP));

/** Book opens, then a page turns, then its content shows. */
export function openBook(book: HTMLElement, reduced: boolean, done?: () => void) {
  const { turn, open } = layers(book);
  frame(turn, 0);
  if (reduced) { done?.(); return; }
  book.classList.add('opening'); Audio.sfx('book_open', { vol: 0.8 }); setTimeout(() => Audio.pick('page', 4, { vol: 0.6 }), STEP * 8);
  // the cover frames stand ~40% taller than the open book: open at 80%, then grow to full size during the page turn
  book.style.transformOrigin = '50% 100%'; book.style.transition = 'none'; book.style.transform = `scale(${SMALL})`;
  open.style.display = 'block'; turn.style.visibility = 'hidden';
  run(open, [0, 1, 2, 3, 4, 5, 6, 7], () => {}, () => {
    open.style.display = 'none'; turn.style.visibility = 'visible';
    book.style.transition = `transform ${STEP * 8}ms ease-out`; book.style.transform = 'scale(1)';
    run(turn, [1, 2, 3, 4, 5, 6, 7, 0], () => {}, () => { book.classList.remove('opening'); book.style.transition = ''; book.style.transform = ''; done?.(); });
  });
}

/** Resting book only (no animation), e.g. when switching sections inside an open book. */
export function restBook(book: HTMLElement) { frame(layers(book).turn, 0); }

/** One page turn; `mid` runs when the page is halfway over (swap the text there). */
export function turnPage(book: HTMLElement, dir: 1 | -1, reduced: boolean, mid: () => void, done?: () => void) {
  const { turn } = layers(book);
  if (reduced) { mid(); done?.(); return; }
  book.classList.add('turning'); Audio.pick('page', 4, { vol: 0.7 });
  const seq = dir > 0 ? [1, 2, 3, 4, 5, 6, 7, 0] : [6, 5, 4, 3, 2, 1, 0];
  run(turn, seq, i => { if (i === 3) mid(); }, () => { book.classList.remove('turning'); done?.(); });
}

/** Closing: the same animation reversed (page turns back, then the cover closes), then `done` hides the book. */
export function closeBook(book: HTMLElement, reduced: boolean, done: () => void) {
  const { turn, open } = layers(book);
  if (reduced || book.classList.contains('opening') || book.classList.contains('closing')) { if (!book.classList.contains('closing')) done(); return; }
  book.classList.add('opening', 'closing'); Audio.pick('page', 4, { vol: 0.5 }); setTimeout(() => Audio.sfx('book_close', { vol: 0.8 }), STEP * 8);
  book.style.transformOrigin = '50% 100%'; book.style.transition = `transform ${STEP * 8}ms ease-in`; book.style.transform = `scale(${SMALL})`;
  run(turn, [7, 6, 5, 4, 3, 2, 1, 0], () => {}, () => {
    turn.style.visibility = 'hidden'; open.style.display = 'block';
    run(open, [7, 6, 5, 4, 3, 2, 1, 0], () => {}, () => {
      open.style.display = 'none'; turn.style.visibility = 'visible'; frame(turn, 0);
      book.classList.remove('opening', 'closing'); book.style.transition = ''; book.style.transform = ''; done();
    });
  });
}
