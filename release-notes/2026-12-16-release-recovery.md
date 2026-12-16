---
category: fixed
audience: users, operators
area: release-pipeline
action: none
breaking: false
---
Docker release validation now follows the build for the exact release tag and commit. If that build fails, validation reports the failed run immediately. The Proxmox updater stages code and dependencies together and can roll back a failed switch without restoring stale library state.
