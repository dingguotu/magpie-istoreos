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

## One package (service + LuCI pages)

A single `magpie` package carries the CLI/service, the procd init script and the LuCI pages; the
separate `luci-app-magpie` package is gone (its sources stay in `luci-app-magpie/` and both builders
fold them into the one package).

- `.ipk` (24.10): OpenWrt gzip tar: `./debian-binary`, `./data.tar.gz`, `./control.tar.gz`.
  control: Package `magpie`, Version `0.1.7217-2`, Architecture `x86_64` or `aarch64_cortex-a53`,
  Section `net`, SourceDateEpoch `1798032364`,
  `Depends: ca-bundle, libstdcpp6, libgcc1, luci-base, luci-compat`; conffile `/etc/config/magpie`.
  39 entries (24 dirs, 15 files) in data.tar.gz: `/usr/bin/magpie` 0755 (official sha above),
  `/usr/bin/magpie-web-url`, `/etc/init.d/magpie` 0755, `/etc/config/magpie` 0644,
  `/usr/libexec/magpie/musl-alias.sh` 0755, `/usr/share/magpie/{README.md,LICENSE}`,
  `/usr/lib/lua/luci/controller/magpie.lua`, `/usr/lib/lua/luci/model/cbi/magpie.lua`,
  `/usr/lib/lua/luci/view/magpie/{overview,console,providers,groups,usage}.htm`,
  `/usr/share/rpcd/acl.d/luci-app-magpie.json`.
- `.apk` (25.12): built with `github.com/M0Rf30/pkgformat/apk/adb` v0.4.4 (ADB block byte-identical to apk mkpkg).
  Info: Version `0.1.7217-r2`, Arch `x86_64` / `aarch64_generic`, License MIT, same Depends.
  Has `/lib/apk/packages/magpie.{list,conffiles,conffiles_static}` per OpenWrt package-pack.mk.
  Unsigned → install `apk add --allow-untrusted`.
  `apkbuilder verify` reads all files and hashes: x86 18 files / 119,095,376 bytes OK;
  arm64 18 files / 109,551,696 bytes OK.
- LuCI sources live in `luci-app-magpie/` (`luasrc/` → `/usr/lib/lua/luci`, `root/` → `/`);
  `tools/build_ipk.py` and `tools/apkbuilder` walk them into the same package as the binary.
  The apk builder de-duplicates names, because `package/files` and `luci-app-magpie/root` both
  contribute `usr`.
- `luac`/`luaparser` parse: controller and CBI OK; shell scripts pass `bash -n`.

## musl Bun (plugins) — the fix, and how it was found

Symptom: `magpie plugin add <name>` failed with
`bun add @magpie-community/…@latest` → `bun-linux-x64-baseline` and `the build doesn't match this
system's C library`.

Root cause, from magpie's own sources:

- `internal/plugin/internal_plugin_bun.go`: `bunTargetFor()` returns `bun-linux-<arch>-musl[-baseline]`
  when `libc.Musl()` is true, and `bunSums` already lists
  `bun-linux-x64-musl-baseline.zip` = `a68553da0160d45be95d8eca6d4a34320877edf6e5b81286d69080cd956bfa74`.
- `internal/libc/libc.go`: `Musl()` only stats `/lib/libc.musl-x86_64.so.1` and
  `/lib/libc.musl-aarch64.so.1` — Alpine's names. OpenWrt ships the same loader as
  `/lib/ld-musl-<arch>.so.1`, so magpie read iStoreOS as glibc and fetched the glibc Bun.
- ELF check of `bun-linux-x64-musl-baseline/bun` (145,268,096 B): `interp=/lib/ld-musl-x86_64.so.1`,
  `NEEDED: libstdc++.so.6, libc.musl-x86_64.so.1` — the alias fixes both roles, and `libstdcpp6`
  plus `libgcc1` supply the rest.

Fix in the package: `/usr/libexec/magpie/musl-alias.sh` creates `/lib/libc.musl-<arch>.so.1` as a
symlink to the OpenWrt loader (idempotent), run by `postinst` and at every service start; `postinst`
also removes a glibc Bun downloaded before the fix; `Depends` gained `libstdcpp6, libgcc1`. Bun is
not bundled — magpie downloads the musl build itself.

### On the router — Bun (iStoreOS 24.10.8, x86_64, 192.168.0.1)

- `opkg install --force-reinstall` of the rebuilt ipk: postinst printed
  `created /lib/libc.musl-x86_64.so.1`; `ls -l` then showed
  `ld-musl-x86_64.so.1 -> libc.so` and `libc.musl-x86_64.so.1 -> ld-musl-x86_64.so.1`.
- `magpie plugin add workbuddy`: `Bun 1.5.0 downloaded in 5s` into
  `/etc/magpie/config/magpie/runtimes/bun/musl/1.5.0/magpie-bun` (145,268,096 B, musl path —
  the checksum matched magpie's built-in sum), host started, plugin installed.
- Result: `workbuddy` / `workbuddy-ai` appear in `/api/providers` under `plugins`, both unsigned in
  (sign-in still to be redone on the router). Groups stayed `ready=false` because every member is
  an unsigned-in plugin provider.

### On the router — the merged package and its pages

Installed by `opkg install --force-reinstall` over the service-only build, after
`opkg remove luci-app-magpie` (the old separate page package). postinst output ended with
`Configuring magpie.`, and the five page files were on disk under
`/usr/lib/lua/luci/view/magpie/`.

The five LuCI pages of the 0.1.7217-1 build (0.1.7217-2 adds 网关 and turns 控制台 into a link — see below), read through the accessibility tree of Edge on the router:

| page | what showed |
|---|---|
| 概览 | ● 运行中 · 0.1.7217 · `serve · pid 22515 · 启动于 2026-12-24T08:25:11Z`; 供应商 3/3 就绪 (grok / sophnet / ChatGPT, keys masked); 今日用量 0 calls, $0.0000; 两条监听提醒 (0.0.0.0:3430, 0.0.0.0:3425) |
| 供应商 | 3/3 API providers with key state and model counts; 插件供应商 lists WorkBuddy AI (18 models) and WorkBuddy (19 models), both 未登录 with `magpie plugin login …` hints; package `@magpie-community/opencode-workbuddy-auth@latest` |
| 路由分组 | 0/3 就绪, the three groups with their members (`workbuddy/…`, `trae-cn/…`); every member is an unsigned-in plugin provider |
| 用量 | totals table (calls, errors, input/output/cache tokens, cost) from `/api/usage?period=today`; 按供应商 / 按模型 say no records for today |
| 控制台 | iframe of magpie's own web UI (kept from the earlier build) |

Two defects found on the router and fixed in the controller before the final build:

1. `magpie status --json` answered `running: false` while the web API was answering, because LuCI's
   `io.popen` has none of the `HOME` / `XDG_*` the init script exports, so the CLI looked in the
   wrong place for its config. The controller now runs it as `env HOME=… XDG_CONFIG_HOME=… magpie
   status --json`.
2. The gateway listens on `0.0.0.0:3425`, and `magpie status` would dial `0.0.0.0`. When the first
   answer says nothing runs, the controller asks again with `--addr 127.0.0.1:<port>`.

Both were confirmed on the router: the page then read `● 运行中 · 0.1.7217 · serve · pid …`.

## Built and published by GitHub Actions

The packages are no longer built on one machine and uploaded by hand: pushing 190 MB over a home
link kept stalling, and a release built that way cannot be reproduced.

`.github/workflows/packages.yml` does it all on GitHub: download `magpie-cli-linux-{amd64,arm64}`
and `SHA256SUMS` from `yetone/magpie-releases`, check them with `sha256sum -c`, build `apkbuilder`
with the Go toolchain, run `tools/build_ipk.py` twice and `apkbuilder build` twice, read every
package back with `verify_ipk.py` / `apkbuilder verify`, write `SHA256SUMS.txt`, keep them as run
artifacts, and `gh release upload --clobber` them onto the tag.

- Run #1 (`workflow_dispatch`, tag `v0.1.7217-1`, upstream `v0.1.7217`, commit `83765b3`): every step
  succeeded. Its 5 assets are the 0.1.7217-1 release (superseded).
- Run #2 (`workflow_dispatch`, tag `v0.1.7217-2`, upstream `v0.1.7217`, commit `27f3247`, the LuCI
  gateway page + console link): every step succeeded. Release `v0.1.7217-2` (id 496163029) holds
  the four packages plus `SHA256SUMS.txt`; this is the current release.

## Final files — dist/SHA256SUMS.txt (CI build, single package, 0.1.7217-2)

```
b4954de198c2915ac0fc1bd0c76bc9102f96d4cb559410649a190b13b0da3bd7  magpie_0.1.7217-2_aarch64_cortex-a53.ipk
c715d262074709df29506cf4f41154c993fccfb8c104d5cc5b77078ff3cdf021  magpie_0.1.7217-2_x86_64.ipk
1052e53ce1781865048ef127bebaf8c0280d9035ebf44deb6ee31462b0e8f7bc  magpie_0.1.7217-2_aarch64_generic.apk
9a541a056e3fb59b9cb4b670d0366de4c078e376a8a592509c7590c7582796bd  magpie_0.1.7217-2_x86_64.apk
```

Sizes: ipk x86_64 52,341,310 B / arm64 48,555,613 B; apk x86_64 54,333,021 B / arm64 50,518,123 B.

`dist/` holds exactly these files, downloaded from the release, so the hashes match the published
`SHA256SUMS.txt` character for character.

## What changed in 0.1.7217-2 — the LuCI pages

- New page **网关** (`luci-app-magpie/luasrc/view/magpie/gateway.htm`): gateway listen address from
  UCI (`gateway_addr`), the client URL `http://<router>:3425/v1`, gateway on/off from
  `/api/settings` (`gatewayOn`), and the caller-key list from `/api/caller-keys` (new controller
  API whitelist entry `callerkeys`). With no keys it says so and points at the magpie console's
  Gateway page.
- **控制台** is no longer an iframe of magpie's web UI. `console.htm` is now a button-link page:
  it opens `http://<host>:<web port>/?k=<web_key>` in a new tab (target=_blank) and shows the URL.
- Menu order: 概览 · 网关 · 供应商 · 路由分组 · 用量 · 服务设置 · 控制台.

Verified on the router: uploaded via 系统 → 文件传输 (`/tmp/upload/magpie_0.1.7217-2_x86_64.ipk`,
49.9 MB) and 安装 reported `Upgrading magpie on root from 0.1.7217-1 to 0.1.7217-2... magpie:
installed. Web UI: ... Configuring magpie.` The tab row then read `概览 网关 供应商 路由分组 用量
服务设置 控制台`. 网关 showed `监听地址 0.0.0.0:3425`, `客户端地址 http://192.168.0.1:3425/v1`,
`● 已开启`, `还没有网关密钥。…`; 控制台 showed the `在新标签页打开 MAGPIE 控制台` link
(href `http://192.168.0.1:3430/?k=…`) with no iframe in the page. 概览 after the install: 6 / 6
就绪, `serve · pid 11960 · 启动于 2026-12-24T13:45:01Z`.

### A local rebuild has other hashes, with the same contents

Building the same sources on this Windows machine gives different SHA-256s because the gzip layer
differs — this host's zlib (1.3.1.zlib-ng) is not the runner's. For the 0.1.7217-1 pair an unpacked
comparison showed the packages are the same: `data.tar.gz` 39 entries in each, same names, types,
modes, sizes and content SHA-256; `control.tar.gz` members (`control` with `Depends: ca-bundle,
libstdcpp6, libgcc1, luci-base, luci-compat`, `conffiles`, `postinst`, `prerm`) byte-identical.

So take the release's files (or the run's artifacts) when you want the published bytes; a local
rebuild is for checking that the sources still produce that package.

The x86_64 ipk on the router through 0.1.7217-1 was an earlier local build of the same sources;
the 0.1.7217-2 x86_64 ipk installed on 2026-12-24 is the CI-built release file. The aarch64
packages carry the same files and pass `verify_ipk.py` / `apkbuilder verify`, but no aarch64
device was available to install them.