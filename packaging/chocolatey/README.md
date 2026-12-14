# ROMarrNG for Chocolatey (Windows x64)

The `romarrng` package definition is a draft for the next fork release. Its
release ZIP URL and checksum are placeholders until ROMarrNG publishes the
matching Windows bundle; the release renderer fills them from that release.
Do not pack or submit this draft yet.

After publication, run `choco pack`, install with
`choco install romarrng --source "."`, and confirm the bundled server starts
before testing upgrades or removal. The package only shims `ROMarrNG.exe`, not
its bundled Python, Git or WebView. App data stays outside the package folder.
Native pack/install validation and Chocolatey Community Repository submission
are pending.
