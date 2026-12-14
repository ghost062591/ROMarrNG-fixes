---
category: security
audience: users, operators
area: browser
action: none
breaking: false
---
The Companion decodes HTML entities in one pass and rejects download links with embedded credentials. [@BlizzHacker](https://github.com/BlizzHacker) and [@badkid](https://github.com/badkid) contributed upstream [CodeQL alert #252](https://github.com/BlizzHacker/romarr/security/code-scanning/252) and [PR #690](https://github.com/BlizzHacker/romarr/pull/690); ROMarrNG independently adapted the fixes.
