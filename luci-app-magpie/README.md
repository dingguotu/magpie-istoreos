# luci-app-magpie (sources)

LuCI 页面的源码。**它不再单独成包**：`tools/build_ipk.py` 和 `tools/apkbuilder` 会把这里的
`luasrc/` 与 `root/` 折进 `magpie` 主包，装一次就同时有服务和页面。

- `luasrc/` → `/usr/lib/lua/luci/`
- `root/` → `/`（rpcd 的 ACL）

## 页面

| 路径 | 文件 | 内容 |
|---|---|---|
| 概览 | `view/magpie/overview.htm` | 运行状态、版本、供应商就绪数、今日用量、启停/重启 |
| 网关 | `view/magpie/gateway.htm` | 网关状态、客户端地址、网关密钥列表 |
| 供应商 | `view/magpie/providers.htm` | API 供应商与插件供应商状态 |
| 路由分组 | `view/magpie/groups.htm` | 分组与成员就绪情况 |
| 用量 | `view/magpie/usage.htm` | 今天/7 天/30 天/全部的调用、Token、花费 |
| 服务设置 | `model/cbi/magpie.lua` | `/etc/config/magpie` 的 LuCI 表单 |
| 控制台 | `view/magpie/console.htm` | 一个「在新标签页打开」的链接，指向 magpie 自己的 Web UI |

`controller/magpie.lua` 提供菜单和 `/admin/services/magpie/api` 这个取数端点：magpie 的 Web API
只认 `magpie_web_<port>` 这个 cookie（Bearer 和 x-api-key 都是 401），LuCI 与它不同源拿不到，所以
由路由器本机带 cookie 请求 `127.0.0.1:3430`，密钥取自 `/etc/config/magpie` 的 `web_key`。
`magpie status --json` 要带 init 脚本那套 `HOME` / `XDG_*` 才找得到配置目录；网关监听 `0.0.0.0`
时再用 `--addr 127.0.0.1:<port>` 复查一次。

## 依赖

主包的 `Depends` 已含 `luci-base`、`luci-compat`（Lua LuCI）。
