# Threat model: Perch

Two products with very different risks. Decide which one you are changing first.

## What we protect

1. **Task text.** It is private and often says more than people expect.
2. **The promise that the Mac app is offline.** See [PRIVACY.md](../PRIVACY.md).
3. **Web accounts,** and the separation between users.
4. **The release identity:** Developer ID certificate and notary credentials.

## Mac app

**Trust boundary:** the user's own macOS account. Anyone who controls that account can read the task file, and that is accepted.

- **No network code.** No analytics, crash reporting, update checks or remote assets. Adding any of these needs Kelvin's decision and a privacy policy change first.
- Store only tasks and preferences, in `~/Library/Application Support/Perch` and user defaults.
- Write the task file atomically. If it cannot be read, show the error; never replace it with an empty list.
- Never log task titles.
- No extra system permissions for convenience.
- Public builds are signed, hardened and notarized through `Scripts/package-release.zsh`. Credentials stay in the keychain.

No need for encryption at rest, app passwords or tamper detection.

## Web workspace

**Trust boundary:** the browser is untrusted. Supabase row-level security is the real barrier between users; checks in the UI are only for convenience.

- Every table has RLS on, limits rows to `auth.uid()`, and grants nothing to `anon`. Policies ship in the same migration as the table.
- Server actions get the user from Supabase, never from a form field, and also filter by `user_id`.
- Only the publishable key is used. A service-role key must never enter this app.
- In-app redirect paths are fixed. The host in auth emails must be one of our own URLs, so Supabase's redirect allow list must contain only those (check it in the dashboard).
- Show our own error messages, not raw provider errors. Password reset does not reveal whether an email is registered.
- Render task titles as text, never as HTML.
- A new stored field, cookie or third-party service updates `PRIVACY.md` and `web/src/app/privacy` in the same change.

## Accepted risks

- Supabase and Vercel can technically access web data. It is not end-to-end encrypted, and we do not claim it is.
- Sign-up may reveal that an email is registered, depending on the Supabase email-confirmation setting.
- Rate limiting is left to Supabase Auth.

## Ask Kelvin first

Any network access in the Mac app, syncing the two products, new third-party services, or changes to auth or RLS.

## Reporting a problem

Open a GitHub issue asking for a private contact. Do not include exploit details or personal data.
