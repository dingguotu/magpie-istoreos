# iStore 商店上架记录（2026-12-24）

## 当前状态

- PR：[istoreos/istore-repo #902](https://github.com/istoreos/istore-repo/pull/902)（base `pending`，open，`PR Validate` 通过）
  - 6 个文件：4 个主包 + `luci-app-magpie` 的 ipk/apk（`bin/.../all/nas_luci/`）
  - 主包 init 已启用官方 CLI 的自动更新（`auto_update=1`）
- PR：[istoreos/openwrt-app-meta #784](https://github.com/istoreos/openwrt-app-meta/pull/784)（base `main`，open，`PR Validate` 通过）
  - `applications/app-meta-magpie/{Makefile,logo.png,entry.sh}`
  - `META_DEPENDS:=+magpie +luci-app-magpie`，`META_LUCI_ENTRY:=/cgi-bin/luci/admin/services/magpie`
- 个人仓库：<https://github.com/dingguotu/magpie-istoreos>
  - [Release v0.1.7217-1](https://github.com/dingguotu/magpie-istoreos/releases/tag/v0.1.7217-1)：6 个包 + SHA256SUMS
- fork 分支：`dingguotu/istore-repo:add-magpie-0.1.7217`、`dingguotu/openwrt-app-meta:add-app-meta-magpie`
- 状态：PR open，等官方 review / merge。

## iStore 的规则（来自官方仓库 README）

- iStoreOS 24.10 用 `opkg`（`.ipk`），25.12 起用 `apk`（`.apk`）；同时支持两种就两种都交。
- istore-repo：ipk 放 `bin/packages/<arch>/<类别>/`，apk 放 `bin/apks/<arch>/<类别>/`；
  只收 x86_64 和 aarch64；aarch64 的 ipk 必须是 `aarch64_cortex-a53` 架构，apk 是 `aarch64_generic`。
  文件名带版本号、不能重名；PR 的目标分支是 `pending`。
- 元数据仓库 openwrt-app-meta：`applications/app-meta-<name>/` 下 `Makefile`、`logo.png`（≤256×256、≤50KB）、
  可选 `config.sh` / `entry.sh`。`META_DEPENDS` 的第一个应是主包；`META_LUCI_ENTRY` 是商店入口的 LuCI URL。
- 官方推荐的新插件入口：PR 源码到 <https://github.com/istoreos/istoreos-app-hub/tree/main/apps>，
  维护者会帮忙打包 IPK/APK 并提交 meta。其他问题：<https://www.koolcenter.com>，邮箱 `admin@linkease.com`。

## 本次提交的文件

主包（istore-repo）：
- `bin/packages/x86_64/nas/magpie_0.1.7217-1_x86_64.ipk`
- `bin/packages/aarch64_cortex-a53/nas/magpie_0.1.7217-1_aarch64_cortex-a53.ipk`
- `bin/apks/x86_64/nas/magpie-0.1.7217-r1.apk`
- `bin/apks/aarch64_generic/nas/magpie-0.1.7217-r1.apk`

LuCI 页面（架构无关，istore-repo）：
- `bin/packages/all/nas_luci/luci-app-magpie_0.1.7217-1_all.ipk`
- `bin/apks/all/nas_luci/luci-app-magpie-0.1.7217-r1.apk`

元数据（openwrt-app-meta）：
- `applications/app-meta-magpie/Makefile`
- `applications/app-meta-magpie/logo.png`
- `applications/app-meta-magpie/entry.sh`

本地候选在 `istore-submission/`，最终产物在 `dist/`。
