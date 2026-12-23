# Verification record — magpie for iStoreOS

Date: 2026-12-23/24 (Asia/Shanghai)

## Upstream artifacts

From https://github.com/yetone/magpie-releases/releases/tag/v0.1.7217 and the release's `SHA256SUMS`:

| asset | size | sha256 |
|---|---:|---|
| `magpie-cli-linux-amd64` | 119,054,498 | `7b0516764bbf7de72d29f3df27012323d37543ee6233a17b48a10d91d02ab45b` |
| `magpie-cli-linux-arm64` | 109,510,818 | `4ad29292a01c3f2fcab18cf82da2629624a4f863ba7f892bc1bb0f78f2b3b3a5` |

Both downloaded through `https://usemagpie.ai/files/v0.1.7217/<name>` and SHA-256 checked equal.

`go version -m magpie-cli-linux-amd64`: go1.26.12; `github.com/yetone/magpie v0.1.7217`;
`CGO_ENABLED=0`, `GOOS=linux GOARCH=amd64 GOAMD64=v1`, tags
`nogui,packedassets,conptypair,packedhelper,grpcnotrace`, `-trimpath=true`.
ELF: `e_machine=62`, no `PT_INTERP` -> statically linked. arm64: `e_machine=183`.

## Main packages (24.10 ipk / 25.12 apk)

- `.ipk` (24.10): OpenWrt gzip tar: `./debian-binary`, `./data.tar.gz`, `./control.tar.gz`.
  control: Package `magpie`, Version `0.1.7217-1`, Architecture `x86_64` or `aarch64_cortex-a53`,
  Depends `ca-bundle`, Section `net`, SourceDateEpoch `1798032364`; conffile `/etc/config/magpie`.
  Files: `/usr/bin/magpie` 0755 (official sha above), `/usr/bin/magpie-web-url`, `/etc/init.d/magpie` 0755,
  `/etc/config/magpie` 0644, `/usr/share/magpie/{README.md,LICENSE}`.
- `.apk` (25.12): built with `github.com/M0Rf30/pkgformat/apk/adb` v0.4.4 (ADB block byte-identical to apk mkpkg).
  Info: Version `0.1.7217-r1`, Arch `x86_64` / `aarch64_generic`, Depends `ca-bundle`, License MIT.
  Has `/lib/apk/packages/magpie.{list,conffiles,conffiles_static}` per OpenWrt package-pack.mk.
  Unsigned → install `apk add --allow-untrusted`.
  `apkbuilder verify` reads all files and hashes: x86 9 files / 119066254 bytes OK; arm 9 / 109522574 OK.
- 24.10 init now reads `auto_update` (default 1) and runs `magpie update auto on 1h` + `magpie settings set autoRestart true`
  (official CLI built-in updater; `magpie update` does not treat opkg/apk as a package manager).
- verify_ipk.py passes for both ipk; shell scripts pass `bash -n`; init dry-run shows expected command/env.

## luci-app-magpie (LuCI page, arch all/noarch)

- Files: `usr/lib/lua/luci/controller/magpie.lua` (菜单 服务 → Magpie),
  `usr/lib/lua/luci/model/cbi/magpie.lua` (设置 CBI), `usr/lib/lua/luci/view/magpie/console.htm`
  (iframe embeds magpie Web UI), `usr/share/rpcd/acl.d/luci-app-magpie.json`.
- ipk `luci-app-magpie_0.1.7217-1_all.ipk` (3298 B): control Architecture `all`,
  Depends `luci-base, luci-compat, magpie`; postinst clears luci caches; all files 0644.
- apk `luci-app-magpie-0.1.7217-r1.apk` (3247 B): Arch `noarch`, Depends `luci-base luci-compat magpie`,
  plus `lib/apk/packages/luci-app-magpie.list`; verify OK (5 files, 4259 bytes).
- `luac` syntax: controller and CBI parsed by Python `luaparser` (both OK).

## Final files — dist/SHA256SUMS.txt (after all changes)

```
9bdd499a36389b4a866eb7766c5fe5efeb74e4df6ea791f795ab8e271b42d157  luci-app-magpie-0.1.7217-r1.apk
c46d7a2ed31ace72ca4100811af0172047b18cfc43be6d5de5cc2476f4d442e2  luci-app-magpie_0.1.7217-1_all.ipk
381fdb6487f8a7e156a623b81fcff9bf54ef7f1bc580b75ba07b14394913812b  magpie_0.1.7217-1_aarch64_cortex-a53.ipk
f60b6167b98f2b72adfb4e11377a525711092edcdae0614ad4937aa03c3cbf71  magpie_0.1.7217-1_aarch64_generic.apk
5e4c4c7391619b64543cfeee1a8c93e64d61d78976390d45a65d439cce9af04a  magpie_0.1.7217-1_x86_64.apk
a36b5ea5a2f7dc1f7c6c603d4eac665886167cc79d948188938f1841146842fa  magpie_0.1.7217-1_x86_64.ipk
```

No real iStoreOS device was available: no on-device install/boot test was run.
