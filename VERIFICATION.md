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
  control: Package `magpie`, Version `0.1.7217-1`, Architecture `x86_64` or `aarch64_cortex-a53`,
  Section `net`, SourceDateEpoch `1798032364`,
  `Depends: ca-bundle, libstdcpp6, libgcc1, luci-base, luci-compat`; conffile `/etc/config/magpie`.
  39 entries (24 dirs, 15 files) in data.tar.gz: `/usr/bin/magpie` 0755 (official sha above),
  `/usr/bin/magpie-web-url`, `/etc/init.d/magpie` 0755, `/etc/config/magpie` 0644,
  `/usr/libexec/magpie/musl-alias.sh` 0755, `/usr/share/magpie/{README.md,LICENSE}`,
  `/usr/lib/lua/luci/controller/magpie.lua`, `/usr/lib/lua/luci/model/cbi/magpie.lua`,
  `/usr/lib/lua/luci/view/magpie/{overview,console,providers,groups,usage}.htm`,
  `/usr/share/rpcd/acl.d/luci-app-magpie.json`.
- `.apk` (25.12): built with `github.com/M0Rf30/pkgformat/apk/adb` v0.4.4 (ADB block byte-identical to apk mkpkg).
  Info: Version `0.1.7217-r1`, Arch `x86_64` / `aarch64_generic`, License MIT, same Depends.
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

The five LuCI pages, read through the accessibility tree of Edge on the router:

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

## Final files — dist/SHA256SUMS.txt (single package, LuCI pages included)

```
d15ae5eaea8a35056504b794a8eb00716194e9bb8c041922b379c151097829b3  magpie_0.1.7217-1_aarch64_cortex-a53.ipk
2f7b758c51cbb843107cd2278250d8c1ada5130fcafb58a632362f56aa5c4892  magpie_0.1.7217-1_aarch64_generic.apk
be10d5be55ab61f9e4ef0de7d72b95854eb6de72d6702b000435a2281bb741ef  magpie_0.1.7217-1_x86_64.apk
3337e2035099adf20d1c92ffced2ee6347d054e7bf879e9aef8416470f1bb7c9  magpie_0.1.7217-1_x86_64.ipk
```

Sizes: ipk x86_64 52,335,247 B / arm64 48,462,663 B; apk x86_64 54,334,209 B / arm64 50,529,732 B.

The x86_64 ipk above is the one running on the router. The aarch64 packages carry the same files
and pass `verify_ipk.py` / `apkbuilder verify`, but no aarch64 device was available to install them.
