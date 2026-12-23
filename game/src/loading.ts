// Loading bar: the kit's scroll track (ui_scroll_track, 52x10) stretched as a 3-slice; its inner groove
// (x 7-45, y 5) fills with the scroll handle's gold as things load.
let el: HTMLElement | null = null, fill: HTMLElement | null = null, shown = 0, held = false;
export const hold = () => { held = true; };   // preview: keep the bar on screen

// scene: 'case' = the case file on the desk (game / case loading), 'blackwater' = the sepia card (backstory); none = plain (room changes)
export function show(label = 'LOADING', scene: 'case' | 'blackwater' | null = null) {
  if (!el) {
    el = document.createElement('div'); el.id = 'loading';
    el.innerHTML = '<div class="lscene"><div class="lbox"><span class="ltxt"></span><div class="ltrack"><i></i></div></div></div>';
    document.body.appendChild(el);
    fill = el.querySelector('i');
  }
  el.dataset.scene = scene ?? '';
  if (scene) {                                           // the title-card frame (480x270 + stone border, 16:9 like both scenes): same scale rule as the backstory
    const pc = Math.max(1, Math.floor(Math.min((innerWidth - 24) / 512, (innerHeight - 24) / 302) * 4) / 4);
    el.style.setProperty('--pc', String(pc));
  }
  (el.querySelector('.ltxt') as HTMLElement).textContent = label;
  el.classList.remove('hidden'); set(0); shown = performance.now();
}
export function set(p: number) { if (fill) fill.style.width = `${Math.round(Math.max(0, Math.min(1, p)) * 100)}%`; }
// keep the bar up long enough to read, then hide
export function hide() {
  if (!el || held) return;
  set(1);
  const wait = Math.max(0, 350 - (performance.now() - shown));
  setTimeout(() => el?.classList.add('hidden'), wait);
}
export const isShown = () => !!el && !el.classList.contains('hidden');

// load a list of images, reporting progress
export let failed = 0;                                      // images that could not be loaded (the broken-projector screen checks this)
export function images(urls: string[], onProgress: (p: number) => void): Promise<void> {
  let n = 0;
  return Promise.all(urls.map(u => new Promise<void>(ok => {
    const i = new Image(); i.onload = () => { n++; onProgress(n / urls.length); ok(); }; i.onerror = () => { failed++; n++; onProgress(n / urls.length); ok(); }; i.src = u;
  }))).then(() => {});
}
