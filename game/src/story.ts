// Story engine for Original 001 (Production Script 20 / Engineering contract).
// All words come from script/story/case001.json; this file only holds state and rules.
import data from '../../script/story/case001.json';
import { EVIDENCE } from './content';

export const STORY = data as any;
export type Phase = 'opening' | 'briefing' | 'investigation' | 'death' | 'finalized';
export type Line = [who: string, mood: string, text: string];

// E01..E23 <-> evidence file keys
export const KEY_OF: Record<string, string> = {};
export const ID_OF: Record<string, string> = {};
for (const [k, e] of Object.entries(EVIDENCE)) if (e.id) { KEY_OF[e.id] = k; ID_OF[k] = e.id; }

export const S = {
  phase: 'opening' as Phase,
  room: 'corridor_and_entrance',
  evidence: new Set<string>(),                    // evidence file keys
  statements: new Map<string, { who: string; text: string }>(),   // A1..A5, W1..W3, C1..C3, G1..G4 (+ briefing answers)
  flags: new Set<string>(),
  pressure: { alden: 0, walter: 0 } as Record<string, number>,
  ending: '' as '' | 'A' | 'B' | 'C',
};

export function reset() {
  S.phase = 'opening'; S.room = 'corridor_and_entrance'; S.evidence.clear(); S.statements.clear(); S.flags.clear();
  S.pressure = { alden: 0, walter: 0 }; S.ending = '';
}
export const save = () => ({ phase: S.phase, room: S.room, evidence: [...S.evidence], statements: [...S.statements], flags: [...S.flags], pressure: S.pressure, ending: S.ending });
export function load(p: any) {
  reset(); if (!p) return;
  S.phase = p.phase ?? 'investigation'; S.room = p.room ?? S.room; S.evidence = new Set(p.evidence ?? []);
  S.statements = new Map(p.statements ?? []); S.flags = new Set(p.flags ?? []); S.pressure = p.pressure ?? S.pressure; S.ending = p.ending ?? '';
}

// ---------------------------------------------------------------- conditions: "E13 & (E07 | E09 | G4)", "death & !guardedWalter"
const has = (t: string) => {
  if (/^E\d\d$/.test(t)) return S.evidence.has(KEY_OF[t]);
  if (/^[AWCG]\d$/.test(t)) return S.statements.has(t);
  if (t === 'death') return S.flags.has('deathFound');
  return S.flags.has(t);
};
export function cond(expr?: string): boolean {
  if (!expr) return true;
  const tok = expr.match(/[A-Za-z0-9_]+|[&|!()]/g) ?? [];
  let i = 0;
  const atom = (): boolean => {
    const t = tok[i++];
    if (t === '!') return !atom();
    if (t === '(') { const v = or(); i++; return v; }
    return has(t);
  };
  const and = (): boolean => { let v = atom(); while (tok[i] === '&') { i++; const r = atom(); v = v && r; } return v; };
  const or = (): boolean => { let v = and(); while (tok[i] === '|') { i++; const r = and(); v = v || r; } return v; };
  return or();
}

// ---------------------------------------------------------------- effects
export type Fx = { granted: string[]; recorded: string[] };
export function apply(effects: string[] | undefined, who: string, said: string): Fx {
  const fx: Fx = { granted: [], recorded: [] };
  for (const e of effects ?? []) {
    const [op, arg] = e.split(':');
    if (op === 'grant') { const k = KEY_OF[arg]; if (k && !S.evidence.has(k)) { S.evidence.add(k); fx.granted.push(k); } }   // idempotent
    else if (op === 'record') { if (!S.statements.has(arg)) { S.statements.set(arg, { who, text: said }); fx.recorded.push(arg); } }
    else if (op === 'set') S.flags.add(arg);
    else if (op === 'clear') S.flags.delete(arg);
    else if (op === 'pressure') {                // two distinct uses set guarded; capped at two
      S.pressure[arg] = Math.min(2, (S.pressure[arg] ?? 0) + 1);
      if (S.pressure[arg] >= 2) S.flags.add('guarded' + arg[0].toUpperCase() + arg.slice(1));
    }
  }
  return fx;
}

// ---------------------------------------------------------------- presentable items: discovered evidence + recorded W2 only
export function presentable(): { id: string; label: string; icon: string; key?: string }[] {
  const ev = Object.entries(ID_OF).filter(([k]) => S.evidence.has(k)).sort((a, b) => a[1].localeCompare(b[1]))
    .map(([k, id]) => ({ id, key: k, label: `${id} · ${EVIDENCE[k].title}`, icon: '/' + EVIDENCE[k].icon }));
  const st = (STORY.statementsPresentable as string[]).filter(id => S.statements.has(id))
    .map(id => ({ id, label: `${id} · ${STORY.characters[S.statements.get(id)!.who]?.name ?? ''} statement`, icon: '/ui/ui_icon_speech.png' }));
  return [...ev, ...st];
}

// ---------------------------------------------------------------- final theory
export type Theory = { answers: Record<string, string>; cites: Record<string, string[]> };   // cites: claim -> E ids
export function judge(t: Theory): 'A' | 'B' | 'C' {
  const Q = STORY.theory.questions as { id: string; options: string[] }[];
  if (!Q.every(q => t.answers[q.id] === q.options[0])) return 'A';      // author answer is listed first
  const cited = (claim: string) => new Set((t.cites[claim] ?? []).filter(id => S.evidence.has(KEY_OF[id])));   // only discovered items count
  const holds = (claim: string, proof: string) => {
    const c = cited(claim);
    const tok = proof.match(/E\d\d|[&|()]/g)!; let i = 0;
    const atom = (): boolean => { const x = tok[i++]; if (x === '(') { const v = or(); i++; return v; } return c.has(x); };
    const and = (): boolean => { let v = atom(); while (tok[i] === '&') { i++; const r = atom(); v = v && r; } return v; };
    const or = (): boolean => { let v = and(); while (tok[i] === '|') { i++; const r = and(); v = v || r; } return v; };
    return or();
  };
  const claims = STORY.theory.claims as { id: string; proof: string; optional?: boolean }[];
  if (!claims.filter(c => !c.optional).every(c => holds(c.id, c.proof))) return 'A';
  return claims.filter(c => c.optional).every(c => holds(c.id, c.proof)) ? 'C' : 'B';
}
// options in a fixed shuffled order per attempt (author answer first in the data, never first by position)
export function shuffled<T>(arr: T[], seed: number): T[] {
  const a = [...arr]; let s = seed || 1;
  for (let i = a.length - 1; i > 0; i--) { s = (s * 1103515245 + 12345) & 0x7fffffff; const j = s % (i + 1); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
