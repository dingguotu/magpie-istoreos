# iStore 商店上架说明（资料整理，2026-12-23）

## 先回答：25.12 要不要 apk？——要

iStoreOS 24.10 的包管理器是 `opkg`，包是 `.ipk`；iStoreOS 25.12 起换成了 `apk`（apk-tools 3），
包是 `.apk`，**两者不通用**（[iStoreOS 大版本升级说明](https://doc.istoreos.com/zh/guide/istoreos/changelog/20260911.html)）。

iStore 官方仓库 [istoreos/istore-repo](https://github.com/istoreos/istore-repo) 的 README 写明：

- ipk 在 `bin/packages/<arch>/`，apk 在 `bin/apks/<arch>/`，对应架构子文件夹；
- 如果一个软件同时支持 opkg 和 apk，**ipk 和 apk 都要上传**；
- 只收 `x86_64` 和 `aarch64`；其中 **aarch64 的 ipk 是 `aarch64_cortex-a53` 架构，apk 是 `aarch64_generic` 架构**。

所以本目录已经备好 4 个包（`dist/`）：x86_64 和 aarch64 各一份 ipk、一份 apk。
aarch64 的 ipk 按仓库要求用了 `aarch64_cortex-a53` 的 Architecture（原来的 aarch64_generic ipk 已删）。

## 上架不是“上传到某个后台”

iStore 没有任何公开的自助上传入口。能核到的官方流程（来自两个官方仓库的 README）是走 GitHub PR：

### 路线 A（官方推荐，提交源码）

[istoreos/openwrt-app-meta](https://github.com/istoreos/openwrt-app-meta) 和
[istoreos/istore-repo](https://github.com/istoreos/istore-repo) 的 README 都说：

> 有新插件则 PR 插件源码到这里：<https://github.com/istoreos/istoreos-app-hub/tree/main/apps>
> 我会一并帮大家打包为 IPK/APK 并一并提交 meta，提交插件更简单些。

即在 [istoreos-app-hub](https://github.com/istoreos/istoreos-app-hub) 的 `apps/<app-name>/` 下按
`docs/app-template.md` 放包目录（`magpie/`、`luci-app-magpie/`、`app-meta-magpie/` 之类），
由维护者统一编译并提交 meta。magpie 不是常规 OpenWrt 源码包（是 Go 官方预编译二进制），
如果走这条路，要先和官方确认能否只提交打包配方/预编译包。

### 路线 B（自己准备二进制 + meta，直接 PR）

1. **主包** PR 到 [istoreos/istore-repo](https://github.com/istoreos/istore-repo)：
   fork → 从 `main` 开分支 → 按下面路径放文件 → PR **目标分支选 `pending`**（`main` 是保护分支）。
   - `bin/packages/x86_64/nas/magpie_0.1.7217-1_x86_64.ipk`
   - `bin/packages/aarch64_cortex-a53/nas/magpie_0.1.7217-1_aarch64_cortex-a53.ipk`
   - `bin/apks/x86_64/nas/magpie-0.1.7217-r1.apk`
   - `bin/apks/aarch64_generic/nas/magpie-0.1.7217-r1.apk`

   README 的要求：文件名必须带版本号，每次上传不能重名；不要是 OpenWrt 官方仓库已存在的包；
   开源软件在 PR 信息里给源码仓库地址（<https://github.com/yetone/magpie>）。

2. **元数据包** PR 到 [istoreos/openwrt-app-meta](https://github.com/istoreos/openwrt-app-meta)：
   新增 `applications/app-meta-magpie/{Makefile,logo.png}`（这里已备好一份候选：
   [`istore-submission/app-meta-magpie/Makefile`](istore-submission/app-meta-magpie/Makefile)、
   [`logo.png`](istore-submission/app-meta-magpie/logo.png)，256×256、6.6 KB，符合 ≤256×256 / ≤50KB）。
   它的 `META_DEPENDS:=+magpie` 指向主包，`META_ARCH:=x86_64 aarch64`。
   `META_LUCI_ENTRY` 暂缺：目前没有 LuCI 页面，iStore 的 entry 通常指 LuCI 页面
   （官方里也有不填 entry 的 `app-meta-nginx` 先例），要“点开就用”最好再补一个 luci-app-magpie 页面。

3. 其他：官方论坛 <https://www.koolcenter.com>；文档站页脚给的邮箱 `admin@linkease.com`。

### 已经替你做好的

`istore-submission/istore-repo/` 就是按 istore-repo 的目录结构放好的 4 个文件（同上路径），
可以直接拷进 fork、提 PR。`istore-submission/app-meta-magpie/` 是 app-meta 的候选项。
`dist/` 里的四个包和它们的 `SHA256SUMS.txt` 是最终产物。

### 还需要你做的

我没有你的 GitHub 账号，不能替你 fork / 提 PR（也不能替你和官方确认）。
你要：登录 GitHub → fork 上面两个仓库 → 按上面路径放文件 → 提 PR（istore-repo 选 `pending` 目标分支）。
也可以直接发邮件到 admin@linkease.com / 在 koolcenter 论坛问，说明想上架 magpie，附上本目录的包。

> 说明：以上来自 2026-12-23 的两个官方仓库 README 和 iStore 文档站；仓库规则可能变化，提交前以当时页面为准。


---

## 已建的 GitHub 仓库（2026-12-23）

- 个人仓库：<https://github.com/dingguotu/magpie-istoreos>
  - GitHub Release 0.1.7217-1（4 个包 + SHA256SUMS）：<https://github.com/dingguotu/magpie-istoreos/releases/tag/v0.1.7217-1>
- fork / 已推分支（尚未开 PR）：
  - dingguotu/istore-repo 分支 dd-magpie-0.1.7217：4 个文件，与 pending 对比 ahead 4 / behind 0
    - <https://github.com/istoreos/istore-repo/compare/pending...dingguotu:add-magpie-0.1.7217?expand=1>
  - dingguotu/openwrt-app-meta 分支 dd-app-meta-magpie：applications/app-meta-magpie/{Makefile,logo.png}
    - <https://github.com/istoreos/openwrt-app-meta/compare/main...dingguotu:add-app-meta-magpie?expand=1>

- 已开 PR：istoreos/istore-repo #902 <https://github.com/istoreos/istore-repo/pull/902>（PR Validate: success）
- 已开 PR：istoreos/openwrt-app-meta #784 <https://github.com/istoreos/openwrt-app-meta/pull/784>（PR Validate: success）

