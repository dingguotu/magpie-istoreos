# magpie for iStoreOS

> GitHub 仓库：<https://github.com/dingguotu/magpie-istoreos> · Releases：<https://github.com/dingguotu/magpie-istoreos/releases/tag/v0.1.7217-1>

把 [yetone/magpie](https://github.com/yetone/magpie) 官方发布的 Linux 终端版（nogui CLI + Web UI）重新打包成
iStoreOS 的 `.ipk`（24.10，opkg）和 `.apk`（25.12，apk）。**只增加启动脚本和 LuCI 页面，没有改官方二进制。**

- 上游：`v0.1.7217`（官方 `magpie-cli-linux-amd64` / `magpie-cli-linux-arm64`，MIT）
- 包版本：ipk `0.1.7217-1`；apk `0.1.7217-r1`
- iStoreOS 24.10 用 `opkg` 装 `.ipk`；25.12 起换 `apk` 装 `.apk`，两种不能互装。
- 文件都在 `dist/`，SHA-256 在 [`dist/SHA256SUMS.txt`](dist/SHA256SUMS.txt)。

## 选包

**主程序 magpie**（按固件选一个）

| 固件 | x86_64 | aarch64 |
|---|---|---|
| iStoreOS 24.10（opkg） | `magpie_0.1.7217-1_x86_64.ipk` | `magpie_0.1.7217-1_aarch64_cortex-a53.ipk` |
| iStoreOS 25.12（apk） | `magpie_0.1.7217-1_x86_64.apk` | `magpie_0.1.7217-1_aarch64_generic.apk` |

**LuCI 页面 luci-app-magpie**（架构无关，装一次即可）

| 固件 | 文件 |
|---|---|
| iStoreOS 24.10（opkg） | `luci-app-magpie_0.1.7217-1_all.ipk` |
| iStoreOS 25.12（apk） | `luci-app-magpie-0.1.7217-r1.apk` |

装完 LuCI 页面后：**服务 → Magpie**。
「控制台」用内嵌 iframe 显示 magpie 自己的 Web UI；「设置」是 `/etc/config/magpie` 的 LuCI 表单。

## 安装

### iStoreOS 24.10（opkg）

```sh
scp magpie_0.1.7217-1_x86_64.ipk luci-app-magpie_0.1.7217-1_all.ipk root@192.168.x.x:/tmp/
# 在路由器上：
opkg update
opkg install /tmp/magpie_0.1.7217-1_x86_64.ipk /tmp/luci-app-magpie_0.1.7217-1_all.ipk
```

### iStoreOS 25.12（apk）

```sh
scp magpie_0.1.7217-1_x86_64.apk luci-app-magpie-0.1.7217-r1.apk root@192.168.x.x:/tmp/
# 在路由器上：
apk add --allow-untrusted /tmp/magpie_0.1.7217-1_x86_64.apk /tmp/luci-app-magpie-0.1.7217-r1.apk
```

apk 包没签 iStoreOS 的私钥，所以要 `--allow-untrusted`。也可以走 LuCI 的「系统 → 软件包 → 上传软件包」
或 iStore 的「手动安装」。卸载：24.10 `opkg remove magpie luci-app-magpie`；25.12 `apk del magpie luci-app-magpie`。

安装脚本会自动：生成一个随机 Web 管理密钥 → 启用并启动 magpie → 把浏览器链接写到
`/etc/magpie/web-url.txt` → 把 `/etc/magpie` 加进 `/etc/sysupgrade.conf`（升级保留数据）。

## 使用

1. LuCI 打开 **服务 → Magpie → 控制台**。
2. 或用 `cat /etc/magpie/web-url.txt` 取得链接（`http://<路由器IP>:3430/?k=<web_key>`），
   `magpie-web-url` 也可以重新生成链接。`?k=` 的 Web 管理密钥等同管理员密码，不要外传。
3. 命令行：`magpie --help`、`magpie status`、`magpie gateway-key add "我的电脑"`、`magpie gateway-key list`。

网关（同机不需要 key；别的机器要带已启用的 gateway key）：

- OpenAI 兼容：`http://<路由器IP>:3425/v1`（Chat Completions、Responses）
- Anthropic：`http://<路由器IP>:3425/v1/messages`
- 模型列表：`http://<路由器IP>:3425/v1/models`

## 配置

`/etc/config/magpie`（LuCI 的「设置」页就是这个文件）：

```
config magpie 'main'
	option enabled '1'                    # 0 = 关闭整个服务
	option gateway_addr '0.0.0.0:3425'     # 只想本机用改成 127.0.0.1:3425
	option web_enabled '1'                # 0 = 不运行 Web UI
	option web_addr '0.0.0.0:3430'
	option web_key '<安装时随机生成>'      # Web UI 链接里的 k= 密钥
	option auto_update '1'                # 跟随官方 CLI 的自动更新，见下一节
```

改完 `/etc/init.d/magpie restart`。服务是 procd：`/etc/init.d/magpie start|stop|restart|enable|disable`；
日志看 `logread -e magpie`。数据目录在 `/etc/magpie/{config,cache,data,state,home}`，升级保留。

## 自动跟进官方更新

magpie 更新很快（一天好几个版本），**不需要改我们这个壳**：magpie 自己带官方更新器，我们的包只是让它
在 iStoreOS 上按官方方式运行。

- 默认 `auto_update '1'`：init 每次启动时执行
  `magpie update auto on 1h` 和 `magpie settings set autoRestart true`。
  之后 `magpie serve --web=...`（我们的服务）会每 1 小时向 usemagpie.ai 检查官方 release，
  下载官方 `magpie-cli-linux-<arch>`、校验签名 SHA-256 后替换 `/usr/bin/magpie`，空闲时自己重启。
- 手动：`magpie update check`、`magpie update`；或直接 `magpie update auto on 24h` / `magpie update auto off`。
- 关掉：LuCI 设置里 `auto_update` 设 0，或 `magpie update auto off`。
- 这个更新器会绕过 opkg/apk，所以 `opkg list-installed` 的版本号不会变（仍显示 0.1.7217），
  但 `magpie --version` 会是新版；重新安装本包会把 `/usr/bin/magpie` 换回包里的 0.1.7217。

## 包内容

主程序（两个格式相同）：

```
/usr/bin/magpie         官方 magpie-cli-linux-<arch> 二进制（原样，未修改）
/usr/bin/magpie-web-url 打印 Web UI 链接的小脚本
/etc/init.d/magpie      procd 启动脚本（含 auto_update 处理）
/etc/config/magpie      UCI 配置（conffiles，升级保留）
/usr/share/magpie/      README / LICENSE
/etc/magpie/{config,cache,data,state,home}/  运行时数据目录
```

LuCI 页面 `luci-app-magpie`：

```
/usr/lib/lua/luci/controller/magpie.lua       菜单：服务 → Magpie
/usr/lib/lua/luci/model/cbi/magpie.lua        设置页
/usr/lib/lua/luci/view/magpie/console.htm     控制台（iframe 嵌 magpie Web UI）
/usr/share/rpcd/acl.d/luci-app-magpie.json
```

- 24.10 `.ipk`：OpenWrt 的 gzip tar（`debian-binary` + `data.tar.gz` + `control.tar.gz`）；
  主包 `Architecture: x86_64` / `aarch64_cortex-a53`，`Depends: ca-bundle`；LuCI 包 `Architecture: all`，
  `Depends: luci-base, luci-compat, magpie`。
- 25.12 `.apk`：apk-tools 3 的 ADB 容器。主包 `Arch: x86_64` / `aarch64_generic`，`Depends: ca-bundle`；
  LuCI 包 `Arch: noarch`，`Depends: [luci-base luci-compat magpie]`。
  按 OpenWrt `package-pack.mk` 的约定，包里还有 `/lib/apk/packages/<name>.{list,conffiles,conffiles_static}`。

## 校验与重新构建

- 官方 `SHA256SUMS`（v0.1.7217）：`magpie-cli-linux-amd64` = `7b051676...d02ab45b`，
  `magpie-cli-linux-arm64` = `4ad29292...f2b3b3a5`；4 个主包的 `/usr/bin/magpie` 与官方文件逐字节一致。
- 官方二进制是 `CGO_ENABLED=0` 的静态链接 Linux Go 程序（没有 PT_INTERP，不需要 glibc/WebKitGTK），
  在 iStoreOS 的 musl 用户空间可直接跑。
- `.apk` 用 `github.com/M0Rf30/pkgformat/apk/adb` 生成并重新读过逐文件校验（见 `VERIFICATION.md`）。

```sh
python tools/build_ipk.py dl/magpie-cli-linux-amd64 x86_64 dist/magpie_0.1.7217-1_x86_64.ipk
python tools/build_ipk.py dl/magpie-cli-linux-arm64 aarch64_cortex-a53 dist/magpie_0.1.7217-1_aarch64_cortex-a53.ipk
python tools/build_luci_ipk.py dist/luci-app-magpie_0.1.7217-1_all.ipk
tools/apkbuilder/apkbuilder.exe build dl/magpie-cli-linux-amd64 x86_64 dist/magpie_0.1.7217-1_x86_64.apk
tools/apkbuilder/apkbuilder.exe build dl/magpie-cli-linux-arm64 aarch64_generic dist/magpie_0.1.7217-1_aarch64_generic.apk
tools/apkbuilder/apkbuilder.exe build-luci dist/luci-app-magpie-0.1.7217-r1.apk
```

iStore 商店上架情况见 [`ISTORE-STORE.md`](ISTORE-STORE.md)，详细校验记录见 [`VERIFICATION.md`](VERIFICATION.md)。
本包是社区重打包，不是 magpie 官方发布；没有在真实 iStoreOS 机器上跑过，仅做了静态检查。端口冲突改配置即可。
