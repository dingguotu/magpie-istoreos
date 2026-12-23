# Verification record — magpie 0.1.7217 ipk (24.10) + apk (25.12)

Date: 2026-12-23 (Asia/Shanghai)

## Upstream artifacts

From https://github.com/yetone/magpie-releases/releases/tag/v0.1.7217 (asset list in the GitHub API)
and the release's `SHA256SUMS`:

| asset | size | sha256 |
|---|---:|---|
| `magpie-cli-linux-amd64` | 119,054,498 | `7b0516764bbf7de72d29f3df27012323d37543ee6233a17b48a10d91d02ab45b` |
| `magpie-cli-linux-arm64` | 109,510,818 | `4ad29292a01c3f2fcab18cf82da2629624a4f863ba7f892bc1bb0f78f2b3b3a5` |

Both downloaded through `https://usemagpie.ai/files/v0.1.7217/<name>` and SHA-256 checked equal.

`go version -m magpie-cli-linux-amd64`:

```
go1.26.12
path  github.com/yetone/magpie
mod   github.com/yetone/magpie  v0.1.7217
build CGO_ENABLED=0
build GOOS=linux GOARCH=amd64 GOAMD64=v1
build -tags=nogui,packedassets,conptypair,packedhelper,grpcnotrace
build -trimpath=true
build vcs.revision=2fbf85dfdbe0d6fe79b7dc6457fa8b86cfdde5cf
```

ELF check: `e_machine=62` (x86-64), no `PT_INTERP` -> statically linked.
(arm64: `e_machine=183`.)

## Built .ipk (iStoreOS 24.10, opkg)

Checked by `tools/verify_ipk.py`:

- outer: gzip tar with exactly `./debian-binary` (4 bytes, "2.0\n"), `./data.tar.gz`, `./control.tar.gz`.
- control.tar.gz: `.`, `./control`, `./conffiles` = `/etc/config/magpie`, `./postinst` (0755), `./prerm` (0755).
- control: Package `magpie`, Version `0.1.7217-1`, Architecture `x86_64` / `aarch64_cortex-a53`,
  Depends `ca-bundle`, Section `net`, SourceDateEpoch `1798032364`.
- data.tar.gz includes `/usr/bin/magpie` (0755), `/etc/init.d/magpie` (0755), `/etc/config/magpie` (0644),
  `/usr/bin/magpie-web-url` (0755), `/usr/share/magpie/{README.md,LICENSE}`.
- `/usr/bin/magpie` inside each ipk has the same SHA-256 as the official release file above.
- All tar entries uid/gid 0 (root), mtime 1798032364 (release time), deterministic build.
- Shell scripts pass `bash -n`; init script dry-run with stubbed procd/config functions shows the
  expected `magpie serve --web=0.0.0.0:3430` command and env.
- The aarch64 archive name follows istore-repo/README.md: "aarch64 的 ipk 是 aarch64_cortex-a53 架构".

## Built .apk (iStoreOS 25.12, apk-tools 3)

Written with `github.com/M0Rf30/pkgformat/apk/adb` v0.4.4 (`tools/apkbuilder`), whose README says its
ADB block is byte-identical to `apk mkpkg` (apk-tools 3.0.9). Written **unsigned** (no iStoreOS key),
so local install needs `apk add --allow-untrusted`.

Read back with the same library (`apkbuilder inspect` / `verify`):

- Info: Name `magpie`, Version `0.1.7217-r1`, Arch `x86_64` / `aarch64_generic`, License `MIT`,
  Origin `magpie`, URL https://github.com/yetone/magpie, Depends `[ca-bundle]`,
  InstalledSize 119066742 (x86_64) / 109523062 (aarch64).
- 17 dirs, entries include `usr/bin/magpie` 0755 + 119054498 bytes (official SHA-256),
  `usr/bin/magpie-web-url` 0755, `etc/init.d/magpie` 0755, `etc/config/magpie` 0644,
  `usr/share/magpie/{README.md,LICENSE}` 0644.
- OpenWrt package-pack.mk metadata: `lib/apk/packages/magpie.list` (6 lines: the payload files),
  `magpie.conffiles` = `/etc/config/magpie`, `magpie.conffiles_static` = path + SHA-256 of shipped config.
- Scripts: PostInstall/PostUpgrade = 1614 bytes, PreDeinstall = 214 bytes.
- `apkbuilder verify` streamed every file: "verify OK: 9 files, 119066742 content bytes (all digests match)"
  and for arm64 109523062 bytes.
- Fields checked against a real OpenWrt 25.12.5 `6in4-29.apk` and `dnsmasq-2.93-r6.apk`, and a real iStore
  `app-meta-linuxbox-0.9.0-r1.apk` (for the app-meta layout).

## Final files (dist/SHA256SUMS.txt)

```
a03fb601d426f237c1b6054f2360e01c140ce5ccb3e680d2ad5acde342042ad7  magpie_0.1.7217-1_aarch64_cortex-a53.ipk
df2381231d444a1568ce5d97abb90e3ab1f5b6c5057126ba3075976252683558  magpie_0.1.7217-1_aarch64_generic.apk
0b9df71b47ac3ee5d149053cdb880d57c0ec8ad269089eda3021771d6d5c9482  magpie_0.1.7217-1_x86_64.apk
beaddcfed15e4efd09aed40caf0c6105adcddcbb7b1981ef70ebdcae62a87b27  magpie_0.1.7217-1_x86_64.ipk
```

No real iStoreOS device was available: no on-device `opkg install` / `apk add` / boot test was run.
