# ROMarrNG for Nix on Linux

The `romarrng` derivation is a draft for the next ROMarrNG release. Its source
archive checksum is a placeholder until the matching fork tag is published;
the release renderer fills it from that tag. Do not build or publish this
draft yet.

After publication, use `nix-build packaging/nix`, then run
`./result/bin/romarrng` and claim it at `http://127.0.0.1:6868`. The package
uses nixpkgs and keeps data outside the Nix store. ROM Hub is not bundled.
This recipe is not listed in nixpkgs, and a native Nix build remains pending.
