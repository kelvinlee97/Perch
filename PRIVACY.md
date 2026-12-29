# Perch Privacy Policy

Last updated: December 29, 2026

This policy has two parts: the Mac app, described first, and the separate [web workspace](#web-workspace).

The Perch Mac app is a local-first macOS application. The app does not require an account and does not collect, transmit, sell, or share personal data.

## Data stored on your Mac

Perch stores the following information locally:

- Tasks, completion state, and reminder times.
- App preferences, including keyboard shortcuts and reminder pause state.

Task data is stored in:

```text
~/Library/Application Support/Perch
```

Perch does not include analytics, advertising, tracking, or third-party data collection SDKs.

## Data retention and deletion

Tasks remain on your Mac until you delete them in Perch. To remove all task data, quit Perch and delete the Perch folder in `~/Library/Application Support`.

Deleting the Perch app does not automatically delete its locally stored task data.

## Network access

The current version of the Mac app does not send task data or app usage data over the internet.

## Web workspace

The web workspace is separate from the Mac app and does not sync with it.

It stores:

- Your email address and sign-in credentials, handled by Supabase Auth.
- Your tasks: title, creation time, reminder time and status, stored in a Supabase database.
- Session cookies that keep you signed in, your language choice in the browser's local storage, and a cookie remembering whether the sidebar is open.

Supabase hosts accounts and data, and Vercel hosts the website. Both can technically access data they process, including ordinary server logs. Tasks are not end-to-end encrypted. Perch adds no analytics or advertising.

You can delete tasks in the workspace. There is no self-service account deletion yet: to delete your account and its data, open a [GitHub issue](https://github.com/kelvinlee97/Perch/issues) asking for a private contact. Do not put personal data in the issue.

## Changes to this policy

If a future version introduces an online service or optional diagnostics, this policy will be updated before that feature is released.

## Contact

A public support contact will be added before the Perch beta download becomes available.
