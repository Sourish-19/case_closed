// Sign-in. Guest works now (progress kept in this browser).
// Google: paste your Firebase web config into ../firebase.config.json, e.g.
//   { "apiKey": "...", "authDomain": "...", "projectId": "...", "appId": "..." }
// and Google sign-in turns on. Each account gets its own save (menus.ts keys progress by user id).
// The Firebase SDK is only downloaded when that file exists and a sign-in actually happens.
export type User = { id: string; name: string; provider: 'guest' | 'google' };

const configs = import.meta.glob('../firebase.config.json', { eager: true, import: 'default' }) as Record<string, Record<string, string>>;
const firebaseConfig = Object.values(configs)[0] ?? null;

const KEY = 'cc_user';
const store = (u: User | null) => { try { if (u) localStorage.setItem(KEY, JSON.stringify(u)); else localStorage.removeItem(KEY); } catch { /* storage blocked: session only */ } };

// Firebase Auth, loaded on demand
let fb: Promise<{ auth: import('firebase/auth').Auth; m: typeof import('firebase/auth') }> | null = null;
const firebase = () => fb ??= (async () => {
  const [{ initializeApp }, m] = await Promise.all([import('firebase/app'), import('firebase/auth')]);
  const auth = m.getAuth(initializeApp(firebaseConfig!));
  await m.setPersistence(auth, m.browserLocalPersistence);   // stay signed in on this device
  return { auth, m };
})();
const fromFirebase = (u: import('firebase/auth').User): User => ({ id: 'google_' + u.uid, name: u.displayName || u.email?.split('@')[0] || 'Detective', provider: 'google' });

export const auth = {
  googleReady: !!firebaseConfig?.apiKey,
  async current(): Promise<User | null> {
    let saved: User | null = null;
    try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch { /* unreadable: signed out */ }
    if (saved?.provider !== 'google' || !this.googleReady) return saved;
    // a Google session: confirm Firebase still has it (signed out elsewhere, or the token expired)
    try {
      const { auth, m } = await firebase();
      const u = await new Promise<import('firebase/auth').User | null>(ok => { const off = m.onAuthStateChanged(auth, x => { off(); ok(x); }); });
      const user = u ? fromFirebase(u) : null; store(user); return user;
    } catch { return saved; }                                 // offline: keep playing as the saved account
  },
  async signInGuest(): Promise<User> {
    const u: User = { id: 'guest', name: 'Guest', provider: 'guest' }; store(u); return u;
  },
  async signInGoogle(): Promise<User | null> {
    if (!this.googleReady) return null;
    try {
      const { auth, m } = await firebase();
      const res = await m.signInWithPopup(auth, new m.GoogleAuthProvider());
      const u = fromFirebase(res.user); store(u); return u;
    } catch (e) {                                              // closed the popup, popup blocked, or offline
      console.warn('Google sign-in did not complete:', (e as { code?: string }).code ?? e);
      return null;
    }
  },
  // delete the Firebase account (Google asks the player to confirm with a fresh sign-in if the last one was long ago)
  async deleteAccount(): Promise<boolean> {
    if (!this.googleReady) { store(null); return true; }
    try {
      const { auth, m } = await firebase(); const u = auth.currentUser;
      if (u) {
        try { await m.deleteUser(u); }
        catch (e) { if ((e as { code?: string }).code !== 'auth/requires-recent-login') throw e; await m.reauthenticateWithPopup(u, new m.GoogleAuthProvider()); await m.deleteUser(u); }
      }
      store(null); return true;
    } catch (e) { console.warn('Account deletion did not complete:', (e as { code?: string }).code ?? e); return false; }
  },
  async signOut() {
    store(null);
    if (this.googleReady && fb) try { const { auth, m } = await firebase(); await m.signOut(auth); } catch { /* already signed out */ }
  },
};
