[Handbook](../README.md) / System map

# From a request to an installed package

Use the distribution **source package** as the unit of maintenance. One source can build several binary packages. For example, the Ubuntu Jammy libgit2 recipe builds both `libgit2-1.1` and `libgit2-dev`. A target combines a distribution, codename and architecture. A release adds a version and an exact recipe commit to that identity.

```mermaid
flowchart TD
  I["Community issue and votes"] --> M["Maintainer review"]
  M --> P["Public packaging repository"]
  P --> C["Package CI on each declared target"]
  C --> R["Reviewed request in package default branch"]
  R --> V["Independent Platform verification"]
  V --> G{"Authorized release and all gates passed?"}
  G -->|No| E["Verification evidence only"]
  G -->|Yes| S["Protected rebuild and digest comparison"]
  S --> D["Public matching source"]
  S --> A{"Binary access policy"}
  A -->|Immediate| B["Immutable public binaries"]
  A -->|Sponsor first| H["Authenticated early APT"]
  H -->|After at least 168 hours and promotion checks| B
  B --> U["Signed public APT snapshot"]
  P --> W["Recipe directory"]
  U --> W
  W --> X["getpatched.dev catalogue"]
```

## Where to make a change

| Owner | Reads and produces |
| --- | --- |
| [requests](https://github.com/getpatched/requests) | Public issues, reactions and reviewed `links.json`. Its workflow updates labels and a public JSON feed. |
| [packaging-libgit2](https://github.com/getpatched/packaging-libgit2) and other `packaging-<source>` repositories | Versioned recipe, patch files, tests, workflow caller and optional request files. Contributors can inspect and reproduce the work here. |
| [actions](https://github.com/getpatched/actions) | Reusable Package CI, validation, build containers, test hooks, paired scans and signed temporary APT checks. Fix shared behavior here. |
| [platform](https://github.com/getpatched/platform) | Target profiles, release policy, installed regressions, independent builds, release workflows, website data and Worker. Changes may affect every package. |
| [docs](https://github.com/getpatched/docs) | This handbook and its example checks. No production credentials or deploy role. |

## Three different records

1. A **community request** describes demand. A maintainer can accept it on the roadmap. Its text, votes and labels grant no build permissions.
2. A **package request** is a reviewed JSON file in a package repository. Platform checks it against the policy, protected refs and public CI evidence. Verification is the safe starting operation.
3. A **release record** binds an approved build to source, binary digests, verification and the channel clock. The Worker serves the active snapshot. Altering the catalogue cannot change release state.

## Where the bytes go

Package CI uses a disposable archive key. It retains reports and build inputs. Platform builds separately and keeps verification evidence and matching source artifacts. For an authorized release the staging workflow rebuilds, checks byte identity and registers private objects with the Worker. Immutable public source is prepared before binary publication. An early binary stays behind sponsor authorization. Public downloads refer to immutable releases and the signed repository metadata ties filenames to hashes.

The Worker serves the website, public APT and early APT on different hostnames. A snapshot builder prepares indexes and a separate signing job signs and activates them after integrity checks. Public packages may also occur in early inventory. Count unique source, target and version combinations when reporting coverage.

**Next** · [Inspect a real recipe](setup.md) or [locate a failing stage](operations.md).
