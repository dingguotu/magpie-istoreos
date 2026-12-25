# iStore 商店上架记录（2026-12-24）

## 当前状态

两个 PR 已由 jannson 合并（2026-12-24）：istore-repo#902 → `pending`，openwrt-app-meta#784 → `main`。**已上架 iStore 商店**（用户已从商店装成功）。

- PR：[istoreos/istore-repo #902](https://github.com/istoreos/istore-repo/pull/902)（base `pending`，open）
  - **4 个文件，全是包**：`bin/packages/{x86_64,aarch64_cortex-a53}/nas/` 的两个 ipk 与
    `bin/apks/{x86_64,aarch64_generic}/nas/` 的两个 apk
  - 先前那两个独立的 `luci-app-magpie` 包已删掉：页面并入主包，装一个就有服务和页面
  - 分支 head：`dingguotu/istore-repo:add-magpie-0.1.7217` @ `10b681a`
- PR：[istoreos/openwrt-app-meta #784](https://github.com/istoreos/openwrt-app-meta/pull/784)（base `main`，open）
  - `applications/app-meta-magpie/{Makefile,logo.png,entry.sh}`
  - `META_DEPENDS:=+magpie`（去掉了 `+luci-app-magpie`），
    `META_LUCI_ENTRY:=/cgi-bin/luci/admin/services/magpie`
  - 分支 head：`dingguotu/openwrt-app-meta:add-app-meta-magpie` @ `7c2a1f2`
- 个人仓库：<https://github.com/dingguotu/magpie-istoreos>
  - [Release v0.1.7217-2](https://github.com/dingguotu/magpie-istoreos/releases/tag/v0.1.7217-2)：
    4 个包 + `SHA256SUMS.txt`，由 GitHub Actions 构建并上传
- 状态：PR open，等官方 review / merge。

## 这条路怎么更新的（都不经本机上传大文件）

- **主包**：`.github/workflows/packages.yml` 在 GitHub 上完成下载上游、校验、打包、回读校验，
  再把 4 个包挂到 Release。本机只推了几 MB 的源码。
- **istore-repo 的包**：fork 的 `main` 上有一份 `.github/workflows/sync-magpie.yml`。它不在 PR
  分支里，所以 PR 的文件列表保持干净；手动跑一次，它从 Release 取 4 个包、`git rm` 掉旧的
  `luci-app-magpie` 两个文件，提交到 `add-magpie-0.1.7217`。
- **openwrt-app-meta**：`META_DEPENDS` 一行用 API 直接改在分支上。

这样避开了本机往 GitHub 推 190 MB——家用网络那条链路一直断。

## iStore 的规则（来自官方仓库 README）

- iStoreOS 24.10 用 `opkg`（`.ipk`），25.12 起用 `apk`（`.apk`）；同时支持两种就两种都交。
- istore-repo：ipk 放 `bin/packages/<arch>/<类别>/`，apk 放 `bin/apks/<arch>/<类别>/`；
  只收 x86_64 和 aarch64；aarch64 的 ipk 必须是 `aarch64_cortex-a53` 架构，apk 是 `aarch64_generic`。
  文件名带版本号、不能重名；PR 的目标分支是 `pending`。
- 元数据仓库 openwrt-app-meta：`applications/app-meta-<name>/` 下 `Makefile`、`logo.png`（≤256×256、≤50KB）、
  可选 `config.sh` / `entry.sh`。`META_DEPENDS` 的第一个应是主包；`META_LUCI_ENTRY` 是商店入口的 LuCI URL。
- 官方推荐的新插件入口：PR 源码到 <https://github.com/istoreos/istoreos-app-hub/tree/main/apps>，
  维护者会帮忙打包 IPK/APK 并提交 meta。其他问题：<https://www.koolcenter.com>，邮箱 `admin@linkease.com`。

## 本次提交的文件（单包版）

istore-repo（4 个包，每台机器只装其中一个）：
- `bin/packages/x86_64/nas/magpie_0.1.7217-2_x86_64.ipk`
- `bin/packages/aarch64_cortex-a53/nas/magpie_0.1.7217-2_aarch64_cortex-a53.ipk`
- `bin/apks/x86_64/nas/magpie-0.1.7217-r2.apk`
- `bin/apks/aarch64_generic/nas/magpie-0.1.7217-r2.apk`

openwrt-app-meta：
- `applications/app-meta-magpie/Makefile`
- `applications/app-meta-magpie/logo.png`
- `applications/app-meta-magpie/entry.sh`

本地候选在 `istore-submission/`（含那份 sync workflow 的副本），最终产物在 `dist/`。

## 后续：按 jannson 的建议提交 app-hub（2026-12-25）

jannson 在 #902 的评论里建议用 mise / luci-app-mise 运行时来装 bun（依赖放独立的硬盘），
并可以把代码提交到 istoreos/istoreos-app-hub 的 apps/。

- PR：<https://github.com/istoreos/istoreos-app-hub/pull/9> —— `apps/magpie/`
  （`magpie/` 单包：Makefile + files + luasrc + root；`app-meta-magpie/`）；加了 syncapps.yaml 映射、
  重新生成 docs/apps-catalog.* 与 docs/app-diagnostics.jsonl。
- Bun：`etc/init.d/magpie` 启动时 `mise-istore which bun` → export `MAGPIE_BUN`；
  管理员 `mise-istore use -g bun@1.5.0` 即可装到 `/mnt` 的 mise runtime_dir。
  注：mise-runtime 的 catalog 暂无 bun（白名单只有 node/python/rust/go/java/zig，收的归档也不含 zip），
  所以先用 jdx mise 本体（mise-istore）。