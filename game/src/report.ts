// Bug reports and feedback: written to the Firebase project's Firestore ("reports" collection; create-only, see firestore.rules).
// The SDK is only downloaded when a report is actually sent.
const configs = import.meta.glob('../firebase.config.json', { eager: true, import: 'default' }) as Record<string, Record<string, string>>;
const config = Object.values(configs)[0] ?? null;
export const reportsReady = !!config?.projectId;

export type Report = { kind: 'bug' | 'feedback'; text: string; uid: string | null; room: string; phase: string };
export async function sendReport(r: Report): Promise<boolean> {
  if (!reportsReady) return false;
  try {
    const [{ getApps, initializeApp }, fs] = await Promise.all([import('firebase/app'), import('firebase/firestore')]);
    const app = getApps()[0] ?? initializeApp(config!);
    const write = fs.addDoc(fs.collection(fs.getFirestore(app), 'reports'), {
      kind: r.kind, text: r.text.slice(0, 2000), uid: r.uid, room: r.room.slice(0, 60), phase: r.phase.slice(0, 30),
      version: 'alpha-' + __BUILD__, browser: navigator.userAgent.slice(0, 300), screen: `${innerWidth}x${innerHeight}`, createdAt: fs.serverTimestamp(),
    });
    // Firestore keeps retrying in the background (no database yet, or offline); give up waiting after 10 s
    const ok = await Promise.race([write.then(() => true), new Promise<boolean>(res => setTimeout(() => res(false), 10000))]);
    return ok;
  } catch (e) { console.warn('Report not sent:', (e as { code?: string }).code ?? e); return false; }
}
