// Story text is read from ../script (the production script split into small files). Nothing is written here.
const files = import.meta.glob('../../script/{dialogue,evidence}/*.md', { query: '?raw', import: 'default', eager: true }) as Record<string, string>;
const file = (p: string) => files[`../../script/${p}.md`] ?? '';

export type Who = 'detective' | 'rowan';
export type Line = { who: Who; mood: string; text: string };
export type Choice = { q: string; answer: Line[] };

export const SPEAKERS = {
  detective: { name: 'THE DETECTIVE', portrait: 'fox' },
  rowan: { name: 'ROWAN', portrait: 'rowan' },
} as const;

const lineRx = /^(DETECTIVE|ROWAN)\s*\(([a-z]+)\):\s*(.+)$/;
const toLine = (s: string): Line | null => {
  const m = s.match(lineRx);
  return m ? { who: m[1].toLowerCase() as Who, mood: m[2], text: m[3].trim() } : null;
};

// "? question" followed by answer lines
export function choices(name: string): Choice[] {
  const out: Choice[] = [];
  for (const raw of file(`dialogue/${name}`).split('\n')) {
    const s = raw.trim();
    if (s.startsWith('? ')) out.push({ q: s.slice(2), answer: [] });
    else { const l = toLine(s); if (l && out.length) out[out.length - 1].answer.push(l); }
  }
  return out;
}

// plain dialogue file, optionally split into "## section" blocks
export function lines(name: string, section?: string): Line[] {
  let txt = file(`dialogue/${name}`);
  if (section) txt = (txt.split(/^## /m).find(b => b.startsWith(section + '\n')) ?? '');
  return txt.split('\n').map(s => toLine(s.trim())).filter((l): l is Line => !!l);
}

import templates from '../../assets/evidence/docs/templates.json';
export type Template = { file: string; w: number; h: number; regions: Record<string, [number, number, number, number]>; ink: string; font: string };
export const TEMPLATES = templates as unknown as Record<string, Template>;

export type Evidence = { key: string; id: string; title: string; template: string; icon: string; art?: string; body: string; note: string; lcd: string; unlock: string };
const field = (txt: string, k: string) => (txt.match(new RegExp(`^#? ?${k}:\\s*(.*)$`, 'm'))?.[1] ?? '').trim();
// existing evidence icons where a matching prop exists; otherwise the document template itself is the icon
const ICONS: Record<string, string> = {        // "Evidence & investigation items" (Figma page 2), one drawing per script item where possible
  exhibition_poster: 'ev_photo_ashford_1987', published_report: 'ev_book_open', preview_roster: 'ev_visitor_register',
  newspaper_clipping: 'ev_photographs', incomplete_manuscript: 'ev_manuscript_bound', publication_agreement: 'ev_note_stamped',
  research_notebook: 'ev_journal', appointment_note: 'ev_page', voice_message: 'ev_archive_tag', access_register: 'ev_keys_brass',
  thomas_letter: 'ev_letter_sealed', records_request: 'ev_restricted_request', old_plan: 'ev_scroll_records',
  catalogue_crosswalk: 'ev_folder', page_thirteen: 'ev_page_xiii', safety_report: 'ev_safety_report', ledger: 'ev_records_ledger',
  foundation_letter: 'ev_letter_wax_seal', scene_observation: 'ev_photograph', medical_report: 'ev_envelope_airmail',
  technician_statement: 'ev_ink_bottle', alden_admission: 'ev_quill', walter_handover: 'ev_keyring',
};
// full-size evidence illustrations (assets/evidence/art) for the inspect view; only ones whose text agrees with the script
// evidence with the user's illustration (assets/evidence/art); ten of them brought in line with the script by art/fix_evidence.py
const ART = new Set(['appointment_note', 'exhibition_poster', 'voice_message', 'published_report', 'preview_roster', 'publication_agreement', 'old_plan',
  'catalogue_crosswalk', 'newspaper_clipping', 'scene_observation', 'medical_report', 'technician_statement', 'alden_admission', 'walter_handover',
  'records_request', 'research_notebook', 'thomas_letter', 'page_thirteen', 'safety_report', 'ledger', 'foundation_letter', 'incomplete_manuscript', 'access_register']);   // the user's art for the last documents (originals in reference/evidence-art)
export function evidence(key: string): Evidence {
  const [head, rest = ''] = file(`evidence/${key}`).split(/^---$/m);
  const tpl = field(head, 'template') || 'form';
  return {
    key, id: field(head, 'id'), title: field(head, 'title') || key, template: tpl,
    icon: `evidence/${ICONS[key] ?? 'ev_page'}.png`, art: ART.has(key) ? `evidence/art/${key}.png` : undefined, note: field(rest, 'note'), lcd: field(rest, 'lcd'), unlock: field(head, 'unlock'),
    body: rest.replace(/^(note|lcd):.*$/gm, '').trim(),
  };
}
// every evidence file in script/evidence (E01-E23), keyed by file name
export const EVIDENCE: Record<string, Evidence> = Object.fromEntries(
  Object.keys(files).filter(f => f.includes('/evidence/')).map(f => f.split('/').pop()!.replace('.md', '')).map(k => [k, evidence(k)]),
);

type Rect = [number, number, number, number];
// room coordinates (744x272). The framed map has no script text, so it has no hotspot.
export const HOTSPOTS: { label: string; rect: Rect; evidence?: string; context?: string }[] = [
  { label: 'Examine the manuscript', rect: [410, 130, 70, 30], evidence: 'incomplete_manuscript' },
  { label: 'Read the papers on the desk', rect: [350, 150, 30, 25], evidence: 'publication_agreement' },
  { label: 'Read the note under the lamp', rect: [470, 150, 30, 20], evidence: 'appointment_note' },
  { label: 'Play the office recorder', rect: [505, 155, 30, 20], evidence: 'voice_message' },
  { label: 'Read the notebook on the side desk', rect: [140, 120, 60, 30], evidence: 'research_notebook' },
  { label: "Search Elias's coat", rect: [630, 70, 40, 90], context: 'coat' },
];

export const ROWAN = { menu: choices('rowan_briefing'), tutorial: lines('tutorial') };
export const CONTEXT = (k: string) => lines('archivist_context', k);
