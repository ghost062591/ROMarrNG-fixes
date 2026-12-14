# ROMarrNG for winget

The draft multi-file manifest is at
`manifests/m/Snapetech/ROMarrNG/0.15.0/`. It targets the path used by
[microsoft/winget-pkgs](https://github.com/microsoft/winget-pkgs), installs
`ROMarrNG-0.15.0-win-x64.zip`, and adds the fork-specific `romarrng` command.

> **Release draft:** The 0.15.0 ZIP is not published yet. Its URL and checksum
> are placeholders; the release workflow fills in the checksum and date from
> the actual ROMarrNG release. Do not submit or install this manifest yet.

After publication, validate with:

```powershell
winget validate --manifest packaging\winget\manifests\m\Snapetech\ROMarrNG\0.15.0
```

Then submit with `wingetcreate` or copy the folder to the matching path in a
fork of `microsoft/winget-pkgs`. The winget-pkgs CI validates and installs the
submission in a clean VM. The Microsoft Store is a separate package and remains
unavailable until ROMarrNG has its own registered product ID.
