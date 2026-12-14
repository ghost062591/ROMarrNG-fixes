# ROMarrNG roadmap

ROMarrNG follows upstream ROMarr while keeping a separately maintained product identity and the SeerrNG provider contract. This roadmap distinguishes shipped fork behavior from work that is only planned.

## Current direction

- Keep the fork synchronized with upstream ROMarr while retaining ROMarrNG security, compatibility, and SeerrNG integration changes.
- Adapt upstream desktop/mobile clients and package manifests to ROMarrNG bundle IDs, support links, image names, release versions, and ownership.
- Validate package recipes against actual ROMarrNG release artifacts before enabling any external store or catalog submission.
- Keep SeerrNG integration scoped to its provider key and documented contract; maintain compatibility aliases and idempotent external request behavior.

## Distribution status

GitHub Releases and `ghcr.io/snapetech-org/romarrng` are the ROMarrNG channels. Android, Apple, Windows, Flatpak, NAS, and other package definitions exist at differing levels of readiness; external store listings and signing identities are not implied. See [package status](docs/STORES.md).

## Non-shipped ideas

- **Google Play, TestFlight/App Store, and Microsoft Store listings:** planned only after ROMarrNG-owned identities, signing, privacy information, and store accounts are configured. Their release jobs are disabled by default.
- **External catalog acceptance:** AUR, Flathub, winget, Homebrew, NAS, and appliance manifests are not claims of accepted publication; each requires its own review and real release checksums.
- **Additional upstream proposals:** not individually evaluated during this synchronization unless noted in [the attribution ledger](UPSTREAM_ATTRIBUTION.md); no implementation is claimed solely because an upstream proposal appears in its history.
