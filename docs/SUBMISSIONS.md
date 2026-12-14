# ROMarrNG app and package submissions

This file tracks ROMarrNG distribution status. Upstream ROMarr listings, IDs, signing keys, and store accounts are not shared with this fork. A package manifest in the repository means the packaging work exists; it does not mean that a store submission was accepted or published.

## Current channels

| Channel | ROMarrNG identity | Status |
|---|---|---|
| GitHub Releases | `snapetech-org/ROMarrNG` | Source and release assets are published here. |
| GitHub Container Registry | `ghcr.io/snapetech-org/romarrng` | Container release channel. |
| Android APK | `org.snapetech.romarrng` | Build/package support is present; signing and public release availability depend on the release workflow. Google Play is not configured. |
| Windows desktop | `Snapetech.ROMarrNG.Desktop` | Build/package support is present; Microsoft Store identity is not registered. |
| Apple clients | `org.snapetech.romarrng` | Unsigned build and test support is present; signing and TestFlight/App Store listing are not configured. |
| Linux/NAS/community packages | See [`packaging/`](../packaging/) | Manifests are prepared at varying maturity; no external catalog acceptance is implied. |

## Future submissions

Before a channel is enabled, register ROMarrNG-owned package and seller identities, confirm the target repository/account, validate the rendered release artifacts and checksums, and document the submission URL and status here. See [STORES.md](STORES.md) and [RELEASING.md](RELEASING.md).
