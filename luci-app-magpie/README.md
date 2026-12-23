# luci-app-magpie

LuCI 页面 for [magpie](https://github.com/yetone/magpie) on iStoreOS / OpenWrt.

- `admin → services → Magpie` → 控制台: embeds magpie's own Web UI (http://<router>:3430/?k=<web_key>) inside LuCI
- `admin → services → Magpie → 设置`: LuCI CBI form for /etc/config/magpie (enabled, gateway_addr, web_enabled, web_addr, web_key, auto_update)

Requires `luci-compat` (Lua LuCI) and `luci-base`.

## Files in the built package

- /usr/lib/lua/luci/controller/magpie.lua
- /usr/lib/lua/luci/model/cbi/magpie.lua
- /usr/lib/lua/luci/view/magpie/console.htm
- /usr/share/rpcd/acl.d/luci-app-magpie.json

## Build

The package is built by `tools/build_luci.py` (ipk) and `tools/apkbuilder` (apk); the packaging source lives here, like an OpenWrt package.

- ipk: `luci-app-magpie_0.1.7217-1_all.ipk` → istore-repo `bin/packages/all/nas_luci/`
- apk: `luci-app-magpie-0.1.7217-r1.apk` → istore-repo `bin/apks/all/nas_luci/`
