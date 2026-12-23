# Publishing CASE CLOSED

The game builds to `game/dist` (about 30 MB). Your design sources in `assets/` stay on disk but are left out of the build.

## One-time setup (Firebase: hosting + Google sign-in)
1. Go to https://console.firebase.google.com, **Add project** (any name, Analytics optional).
2. **Build → Authentication → Get started → Sign-in method → Google → Enable**, pick a support email, Save.
3. **Project settings (gear) → General → Your apps → Web (`</>`)**, register an app (no hosting checkbox needed).
   Copy the `firebaseConfig` values into `game/firebase.config.json`:
   ```json
   { "apiKey": "...", "authDomain": "...", "projectId": "...", "appId": "..." }
   ```
   (These web keys are public by design; Firebase security comes from the authorised domains below.)
4. **Authentication → Settings → Authorised domains**: `localhost` is there already; your hosting domain is added automatically when you deploy.
5. Install the CLI once: `npm install -g firebase-tools`, then `firebase login`.

## Every release
```
cd game
npm run build
firebase deploy --only hosting --project <your-project-id>
```
Unknown addresses are sent to the game, which shows the "Wrong door" (404) screen.
