# magpie for iStoreOS — ipk（24.10）+ apk（25.12）安装包

> GitHub Releases 下载：<https://github.com/dingguotu/magpie-istoreos/releases/tag/v0.1.7217-1>

把 [yetone/magpie](https://github.com/yetone/magpie) 官方发布的 **Linux 终端版（nogui CLI，带 Web UI）** 重新打包成
iStoreOS 的软件包。本包只增加了 OpenWrt 的 procd 启动脚本和配置，**没有改动官方二进制**。

- 上游版本：`v0.1.7217`（2026-12-23 发布，官方 `magpie-cli-linux-amd64` / `magpie-cli-linux-arm64`）
- 包版本：24.10 的 ipk 是 `0.1.7217-1`；25.12 的 apk 是 `0.1.7217-r1`
- iStoreOS 24.10 用 `opkg` 装 `.ipk`；iStoreOS 25.12 起包管理器换成 `apk`，用 `.apk`（两种包**不能互装**）
- 文件在 [`dist/`](dist/)：

| 文件 | 固件（包管理） | 架构 |
|---|---|---|
| `magpie_0.1.7217-1_x86_64.ipk` | iStoreOS 24.10（opkg） | x86_64 — **你的 24.10.8 机器用这个** |
| `magpie_0.1.7217-1_aarch64_cortex-a53.ipk` | iStoreOS 24.10（opkg） | aarch64_cortex-a53（iStore 仓库对 24.10 ARM64 的架构名） |
| `magpie_0.1.7217-1_x86_64.apk` | iStoreOS 25.12（apk） | x86_64 |
| `magpie_0.1.7217-1_aarch64_generic.apk` | iStoreOS 25.12（apk） | aarch64_generic |
| `SHA256SUMS.txt` | | 上面 4 个包的 SHA-256 |

在 `dist/` 目录下校验：`sha256sum -c SHA256SUMS.txt`

## 安装

### iStoreOS 24.10：.ipk（SSH）

```sh
scp magpie_0.1.7217-1_x86_64.ipk root@192.168.x.x:/tmp/
# 在路由器上：
opkg update
opkg install /tmp/magpie_0.1.7217-1_x86_64.ipk
```

如果 `opkg` 提示缺 `ca-bundle`，先 `opkg update && opkg install ca-bundle`（或者临时用 `opkg install --force-depends ...`）。

### iStoreOS 25.12：.apk（SSH）

```sh
scp magpie_0.1.7217-1_x86_64.apk root@192.168.x.x:/tmp/
# 在路由器上：
apk add --allow-untrusted /tmp/magpie_0.1.7217-1_x86_64.apk
```

这个 apk 没有用 iStoreOS 的私钥签名，所以本地安装要加 `--allow-untrusted`。
`apk info -e magpie` 可确认已装；卸载 `apk del magpie`。要重装加 `--force-reinstall`。

### iStoreOS 页面

24.10 可走 **系统 → 文件传输** 上传到 `/tmp/`，再到 **系统 → 软件包 → 上传软件包**（或 iStore 的「手动安装」）安装。
25.12 同理，选对应的 `.apk`（或者用上面的 SSH 命令）。

安装脚本会自动：生成一个随机 Web UI 密钥 → 启用并启动 `magpie` 服务 →
把浏览器链接写到 `/etc/magpie/web-url.txt`，并把 `/etc/magpie` 加进 `/etc/sysupgrade.conf`（升级保留数据）。

## 装好之后

```sh
cat /etc/magpie/web-url.txt      # 例如 http://192.168.1.1:3430/?k=<随机密钥>
magpie-web-url                    # 同上，重新获取
```

用浏览器打开这个链接就是 magpie 的完整 Web UI（Providers / Gateway / Usage / Settings …）。
链接里的 `k=` 是 Web 管理密钥（存在 `/etc/config/magpie` 的 `web_key`），**等同于管理员密码，不要外传**。

其他常用命令：

```sh
magpie --help
magpie status                    # 当前是否有 magpie 在服务网关
magpie gateway-key add "我的电脑"  # 给别的电脑用的 gateway key（会打印一次）
magpie gateway-key list
```

网关地址（同机使用不需要 key，其他机器需要带一个已启用的 gateway key）：

- OpenAI 兼容：`http://<路由器IP>:3425/v1`（Chat Completions、Responses）
- Anthropic：`http://<路由器IP>:3425`（`/v1/messages`）
- 模型列表：`http://<路由器IP>:3425/v1/models`

## 服务与配置

- 服务脚本：`/etc/init.d/magpie`（procd）
  - `/etc/init.d/magpie start|stop|restart|enable|disable`
  - 开机自启：安装时已 `enable`（`/etc/rc.d/S95magpie`）
  - 日志：`logread -e magpie`（服务 stdout/stderr 进 syslog）
- UCI 配置：`/etc/config/magpie`

```
config magpie 'main'
	option enabled '1'                    # 0 关掉整个服务
	option gateway_addr '0.0.0.0:3425'     # 网关监听地址；只想本机用改成 127.0.0.1:3425
	option web_enabled '1'                # 0 关掉浏览器界面
	option web_addr '0.0.0.0:3430'         # Web UI 监听地址
	option web_key '<安装时随机生成>'      # Web UI 链接里的 k= 密钥
```

改完配置后：`/etc/init.d/magpie restart`（或者 `/etc/init.d/magpie reload`）。

- 数据目录（都在 `/etc/magpie`，升级保留）：
  - `/etc/magpie/config` → `XDG_CONFIG_HOME`（magpie 的配置、providers、用量等）
  - `/etc/magpie/cache`、`/etc/magpie/data`、`/etc/magpie/state`
  - `/etc/magpie/home` → `HOME`
- 端口：网关 `3425`、Web UI `3430`。局域网内的访问：
  - 网关：`MAGPIE_ADDR=0.0.0.0:3425` 在网络上是开放的，**但非本机请求必须带已启用的 gateway key**，否则 401（magpie 的规则）。
  - Web UI：`0.0.0.0:3430`，**必须带 `?k=<web_key>`**；这是完整管理权限。只在本机用可把 `web_addr` 改成 `127.0.0.1:3430`。
- 不要用 `magpie update` 自更新（它会把 `/usr/bin/magpie` 换成不受 opkg/apk 管理的文件）；升级请装新的包。
- 卸载：24.10 `opkg remove magpie`；25.12 `apk del magpie`（都会先停服务）。配置和 `/etc/magpie` 数据会保留，想全清：`rm -rf /etc/magpie /etc/config/magpie`。
- 如果要用插件 / MCP 的 npm 类工具，需要自己装 node（`opkg install node` 或 `apk add nodejs`）——不是运行 magpie 本体的必需项。
- `ca-bundle` 是建议依赖（两种包都声明了 `Depends: ca-bundle`）：HTTPS 调各 provider / 更新模型目录时需要系统 CA 证书。iStoreOS 一般自带。

## 包内容

```
/usr/bin/magpie         官方 magpie-cli-linux-<arch> 二进制（原样，未修改）
/usr/bin/magpie-web-url 打印浏览器链接的小脚本
/etc/init.d/magpie      procd 启动脚本
/etc/config/magpie      UCI 配置（conffiles，升级保留）
/usr/share/magpie/      说明文件
/etc/magpie/{config,cache,data,state,home}/  运行时数据目录（空）
```

- 24.10 `.ipk`：OpenWrt 的 gzip tar 格式（`debian-binary` + `data.tar.gz` + `control.tar.gz`），control 里 `Architecture: x86_64` 或 `aarch64_cortex-a53`，`Depends: ca-bundle`，`Section: net`。
- 25.12 `.apk`：apk-tools 3 的 ADB 容器（`ADB.` / `ADBd` 开头，不是 tar.gz 能手工拼的）。元数据里 `Arch: x86_64` 或 `aarch64_generic`，`Depends: ca-bundle`。
  按 OpenWrt `package-pack.mk` 的约定，包里另有 `/lib/apk/packages/magpie.{list,conffiles,conffiles_static}`。
- 两个格式的 postinst / post-upgrade / pre-deinstall 是同一套脚本：生成 web_key、启用并启动服务。

## 校验 / 溯源

- 官方 `SHA256SUMS`（v0.1.7217）里：
  - `magpie-cli-linux-amd64`：`7b0516764bbf7de72d29f3df27012323d37543ee6233a17b48a10d91d02ab45b`
  - `magpie-cli-linux-arm64`：`4ad29292a01c3f2fcab18cf82da2629624a4f863ba7f892bc1bb0f78f2b3b3a5`
- 4 个包里的 `/usr/bin/magpie` 都与上面两个官方文件逐字节一致（构建时会校验）。
- 该二进制来自官方 `release-cli` 构建：`CGO_ENABLED=0`、`GOOS=linux`、`-tags nogui,packedassets,conptypair,packedhelper,grpcnotrace`、
  `-trimpath`，Go 1.26.12，**静态链接**（无 PT_INTERP，不依赖 glibc/WebKitGTK），能在 iStoreOS 的 musl 用户空间直接跑。
- 25.12 `.apk` 用 `github.com/M0Rf30/pkgformat/apk/adb`（Go）生成，该库的 ADB block 与 apk-tools 3.0.9 `apk mkpkg` 字节一致；
  已用它的 Reader 重新读包，逐个文件 SHA-256 校验通过（见 `VERIFICATION.md`）。

## 重新构建

```sh
python tools/build_ipk.py dl/magpie-cli-linux-amd64 x86_64 dist/magpie_0.1.7217-1_x86_64.ipk
python tools/build_ipk.py dl/magpie-cli-linux-arm64 aarch64_cortex-a53 dist/magpie_0.1.7217-1_aarch64_cortex-a53.ipk

cd tools/apkbuilder && go build -o apkbuilder.exe . && cd ../..
tools/apkbuilder/apkbuilder.exe build dl/magpie-cli-linux-amd64 x86_64 dist/magpie_0.1.7217-1_x86_64.apk
tools/apkbuilder/apkbuilder.exe build dl/magpie-cli-linux-arm64 aarch64_generic dist/magpie_0.1.7217-1_aarch64_generic.apk
```

`build_ipk.py` 是 Python 标准库写的 ipk 打包器；`tools/apkbuilder` 是调用 pkgformat 的 Go 小工具（源码和依赖都在 `tools/` 下）。
构建是确定性的（所有 mtime 用 release 的发布时间戳）。

iStore 商店上架不是自助上传，流程和要求见 [`ISTORE-STORE.md`](ISTORE-STORE.md)。

## 说明

- 本包为社区重打包，不是 magpie 官方发布的包；magpie 许可证 MIT（见 `LICENSE`）。
- 仅做了静态检查（ipk 结构、control 字段、tar 权限、apk 逐文件 SHA-256、ELF 静态链接、官方 SHA-256 一致），**没有在真实 iStoreOS 机器上跑过**；
  如果你的机器上 3430/3425 端口被占用，改 `/etc/config/magpie` 里的端口即可。
