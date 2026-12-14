# Upstream synchronization and fork contract

**Reviewed:** 2026-12-14. ROMarrNG is synchronized to upstream ROMarr commit [`a0b1a0ac111a0401453cd49b55719ab0baff7cf9`](https://github.com/BlizzHacker/romarr/commit/a0b1a0ac111a0401453cd49b55719ab0baff7cf9), the upstream `main` tip at review time. The upstream repository has a reset, parentless history relative to ROMarrNG's previous sync point, so this integration records the upstream tip as a merge parent after resolving the tree from the last shared ROMarrNG snapshot.

The migration takes current upstream code as the base where implementations overlapped, then restores ROMarrNG-only routes, authentication scope, state behavior, and UI/API compatibility where upstream lacks the fork contract. Conflicts were assessed at the file/hunk level; obsolete fork-only code was removed when the upstream implementation superseded it.

## ROMarrNG contract retained

- SeerrNG uses the dedicated `/api/integration/seerrng/v1` contract (with the existing `/api/v1/integration` compatibility routes), its provider-scoped API key, bounded request bodies, rate limits, idempotent dispatch, and request-scoped asset behavior. See [SeerrNG integration](SEERRNG-INTEGRATION.md).
- ROMarrNG uses independent application and package IDs, release versions, container ownership, support URLs, and store targets. Upstream store IDs and credentials are not reused.
- ROMarrNG's supported security fixes, localization data, runtime contracts, and state compatibility remain part of the fork even where upstream has newer implementation code.

## Upstream features adopted

The current baseline brings upstream client applications, additional download clients and integrations, new package formats, UI and workflow improvements, platform metadata, and recent fixes. Each feature still requires fork-specific validation before a ROMarrNG store release. The upstream tree is credited in [UPSTREAM_ATTRIBUTION.md](../UPSTREAM_ATTRIBUTION.md); this parity note does not claim upstream authors contributed directly to ROMarrNG.

## Non-shipped and pending

- **App stores and signed mobile builds:** pending fork-owned registrations and signing configuration.
- **Community catalogs:** manifests are prepared but have not been accepted merely by appearing in this repository.
- **Upstream policy/compliance worksheets and listing claims:** upstream-specific claims were removed or relabeled as non-shipped.
- **Upstream proposals not explicitly selected during the merge:** not reviewed for ROMarrNG and not represented as implemented.
