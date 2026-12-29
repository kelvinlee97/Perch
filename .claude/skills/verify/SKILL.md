---
name: verify
description: Verify a Perch change before opening or merging a pull request. Use after any edit to web/, Sources/, Tests/, Package.swift or Scripts/.
---

# Verify Perch

Run the part that matches the change. CI (`.github/workflows/ci.yml`) runs both.

## Web (`web/`)

```bash
cd web
npm ci
npm run verify   # lint, build, typecheck, test, smoke
```

For a UI change, also run `npm run start`, open the changed page at 320px and desktop width, and attach screenshots. Use fake accounts and data only.

## Mac (needs macOS with a Swift 6 toolchain)

```zsh
swift format lint --strict -r Sources Tests Package.swift
swift build
zsh Scripts/test.zsh
PERCH_BUNDLE_ID=com.example.perch zsh Scripts/package-app.zsh
```

On Linux these cannot build the app: let the `macos` CI job run them.
CI does not exercise the UI. For a UI change, launch `release/Perch.app` on a Mac and try the changed interaction; otherwise report it as unverified.
