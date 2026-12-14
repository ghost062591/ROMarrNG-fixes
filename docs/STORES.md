# ROMarrNG stores and packages

This is the ROMarrNG package status. A manifest or build workflow does not imply an external listing is live. Upstream ROMarr accounts, listings, package IDs and pull requests are not ROMarrNG channels.

| Channel | ROMarrNG package identity | Status |
|---|---|---|
| GitHub Releases | `snapetech-org/ROMarrNG` | Primary release channel. |
| GHCR | `ghcr.io/snapetech-org/romarrng` | Container release channel. |
| Android | `org.snapetech.romarrng` | App and APK build support is present; Google Play publication is disabled until ROMarrNG has its own listing and `ROMARRNG_PLAY_STORE_READY=true`. |
| Apple | `org.snapetech.romarrng` | Client source and unsigned CI builds are present; App Store Connect publishing is disabled until the fork has its own listing and `ROMARRNG_APPLE_STORE_READY=true`. |
| Microsoft Store | `Snapetech.ROMarrNG.Desktop` | MSIX build support is present; Store publication is disabled until ROMarrNG has its own product ID and `ROMARRNG_MS_STORE_READY=true`. |
| winget | `Snapetech.ROMarrNG` | Manifest is prepared under `packaging/winget`; submission requires release artifact validation and a ROMarrNG-owned package entry. |
| Homebrew | `romarr` formula | Formula is prepared; publishing requires the ROMarrNG tap `snapetech-org/homebrew-romarrng` and `ROMARRNG_HOMEBREW_TAP_READY=true`. |
| Flatpak / NAS / appliance packages | See [`packaging/`](../packaging/) | Manifests and build recipes are at varying maturity. No external catalog acceptance is claimed. |

## Release checks

The release pipeline renders package versions and checksums from the actual ROMarrNG release assets. Store publication jobs stay disabled until a ROMarrNG-owned listing is registered, the corresponding repository variables and secrets are configured, and the identity has been verified. Do not copy upstream IDs, signing keys, seller accounts, or repository targets into this fork.

For contribution and support, use this repository's [issues](https://github.com/snapetech-org/ROMarrNG/issues) and [release notes](https://github.com/snapetech-org/ROMarrNG/releases).
