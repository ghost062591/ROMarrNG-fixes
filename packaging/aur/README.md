# ROMarrNG for Arch Linux

The `romarrng` AUR recipe is a draft for the next ROMarrNG release. Its source
archive checksum is a placeholder until the fork tag is published; do not
build or submit it yet. The release renderer will replace the placeholder from
the actual source archive.

After publication, run `makepkg --verifysource`, then `makepkg -si` as a normal
user. Run `romarrng` and claim it at `http://127.0.0.1:6868` before configuring
LAN access. State defaults to `~/.local/share/romarr`; games default to
`~/Games/ROMs` and can be changed with `ROMARR_LIBRARY`. ROM Hub is not bundled.

Before publishing to the AUR, regenerate `.SRCINFO`, check for a package-name
collision, and test on an Arch VM. Native build and AUR submission remain
pending.

### Release-candidate rehearsal

Arch's `pkgver` cannot contain a hyphen. A source tag such as
`v0.15.0-rc.1` therefore uses `pkgver=0.15.0rc1` while
`_upstream_version=0.15.0-rc.1` retains the exact GitHub source basename,
unpack directory, and ROMarrNG runtime version. Keep `.SRCINFO` aligned with
the recipe. A pre-release packaging rehearsal also needs the exact release
record, Windows ZIP, signed `SHA256SUMS.txt`, and matching `.sigstore.json`
bundles. This does not enable pre-release store or registry publishing.
