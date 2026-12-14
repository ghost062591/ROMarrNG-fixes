# ROMarrNG in Chrome and ChromeOS

ROMarrNG provides an installable web app from your running server, two optional
browser extensions, and a standalone Manifest V3 companion. These are clients;
they do not include a ROMarrNG server or emulator.

## Install the web app

Open your ROMarrNG server in Chrome and sign in. Serve it at the origin root
through HTTPS with a valid certificate (`localhost` is suitable for
development). ChromeOS installs the same web app in its own window. The service
worker supports registration only: it adds no offline cache or background sync,
and the app needs a network connection. Reverse proxies must preserve the root
path; subpath deployments are not supported by the server UI.

## ROMarrNG Companion

`desktop/chrome-companion` is an optional Manifest V3 extension for Chrome,
Brave, Edge, and ChromeOS. Standalone mode scans the active page for game
archives, signed download links, torrents, NZBs, forms, and media. A user-started
crawler can follow same-origin catalog pages. The extension can download files
through the browser, hash files in a folder the user selects, and keep a local
history. No server is needed for these local features.

Remote mode can send a selected HTTP(S) or magnet link to your ROMarrNG server
through `POST /api/v1/release/push`, check server status, and open Library,
Queue, ROM Hub, Emulators, or Settings. It uses the server's normal download
and import flow. The existing SeerrNG provider endpoint and its scoped key are
unchanged; see [SeerrNG integration](SEERRNG-INTEGRATION.md).

The extension requests access to a site only when you choose to scan or crawl
it, or connect to that server. It does not run a content script on every page.
The server URL must use HTTPS, except loopback addresses for local development.
The optional ROMarrNG API key is kept in that Chrome profile's local extension
storage and sent only to the server origin you configured. It is not synced by
the extension. Local history omits URL query values commonly used for keys,
tokens, signatures, and credentials. Do not paste secrets into profile names.

Load the unpacked extension from `desktop/chrome-companion` in
`chrome://extensions`, or build its deterministic ZIP:

```sh
python3 desktop/chrome-companion/package.py romarrng-chrome-companion-0.15.0.zip
```

The ZIP is attached to ROMarrNG GitHub releases. It is not currently listed in
the Chrome Web Store or Edge Add-ons. Store submission jobs stay disabled until
ROMarrNG-owned listings and their privacy and support pages are ready. The
extension has no remote scripts, telemetry, or cookie-reading permission.

## ROMarrNG Server Launcher

`desktop/chrome` is a smaller extension for saving server profiles and opening
Library, Queue, Emulators, or Settings in a browser tab. It requests only
`storage` at install; it requests host access when you connect to a saved
server. It stores profile names and URLs in the local Chrome profile and does
not make background server API calls. Sign in on the opened server tab.

## Privacy and package status

The Companion can inspect page links after you invoke its popup or crawler. The
user-selected local folder is read only for file names, sizes, and hashes; files
are not uploaded by that scan. If you choose Remote mode, the selected link and
optional API key are sent to the configured ROMarrNG server. Chrome downloads
follow Chrome's normal download behavior. Extension history and profile data
remain in local extension storage until you clear them or uninstall the
extension.

The PWA is installed from your ROMarrNG server and needs no store listing. The
Companion ZIP is distributed as a GitHub release asset. ROMarrNG does not claim
a Chrome Web Store or Edge Add-ons listing or approval. Store publishers use
fork-owned identifiers and credentials only after those listings are
configured.

## Upstream verification note

The upstream implementation records checks of the extension in Chromium and
tests for manifest scope, URL parsing, crawler limits, endpoint behavior, and
reproducible ZIP output. ROMarrNG's hosted PR workflows validate the adapted
fork package before its release. ChromeOS hardware and store review remain
separate checks.
