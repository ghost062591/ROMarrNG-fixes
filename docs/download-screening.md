# Download screening

Completed downloads that match the ROMarrNG queue can be screened during
scheduled imports and **Import completed now**. ROMarrNG already supports
ClamAV, Defender, and MWM through its scanner settings. This page documents the
additional VirusTotal hash screening and its private quarantine behavior.

- **ClamAV** uses the configured ClamAV address, which can be TCP or a Unix
  socket. Use **Test ClamAV connection** to check the address
  before saving. The test checks that the daemon responds. Keep its signatures
  current and keep its unauthenticated TCP socket on a trusted private network.
  Set `AlertExceedsMax yes` and `AlertEncrypted yes` in `clamd.conf` so the
  daemon reports skipped scans. Size limits such as `StreamMaxLength`,
  `MaxFileSize`, and `MaxScanSize` must accommodate the files you expect to import.
- **VirusTotal** uses your API key to retrieve existing reports by SHA-256.
  It sends hashes only. The detection threshold counts malicious and suspicious
  engine results together and defaults to two. Enable **Hold files with no
  VirusTotal report** to require an existing report for every screened file.
  Authentication errors, rate limits, and missing analysis results hold the
  download for review.

When VirusTotal screening is enabled, ROMarrNG makes a private copy of the
completed file or directory, then checks SHA-256 reports for the copy and
readable ZIP, 7z, and RAR members, including companion files the ROM importer
would otherwise skip. Nested archives are screened within archive depth, time,
and size limits. The copy requires free space on the ROMarrNG state volume and
is removed after a clean import.

## Review held and quarantined downloads

**Activity → Queue** shows held downloads and the reason. After correcting the
scanner, the file, or the unknown-hash policy, choose **Import completed now**
to run the checks again. A held download stays blocked if both scanners are
disabled. **Activity → History** and the application logs record the results
and identify the affected files.

A VirusTotal detection blocks the entire transfer and retains the private copy
with an incident record. **Settings → Media Management → Quarantined downloads**
lists incidents even after a queue row is removed. Quarantine is stored beside
the ROMarrNG state file in `.<state-file-stem>-download-screening/<incident-id>`
(`/config/.romarr-download-screening/<incident-id>` in the default container).
Keep this directory outside all download and game library roots. Review and
remove quarantined copies from the host as appropriate. The download
client keeps its original copy and continues managing it, including seeding.
