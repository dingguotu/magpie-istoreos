-- LuCI controller for the magpie page (iStoreOS / OpenWrt, Lua LuCI).

module("luci.controller.magpie", package.seeall)

function index()
	if not nixio.fs.access("/etc/config/magpie") then
		return
	end

	entry({"admin", "services", "magpie"}, alias("admin", "services", "magpie", "console"), _("Magpie"), 90).dependent = true
	entry({"admin", "services", "magpie", "console"}, template("magpie/console"), _("控制台"), 1, true)
	entry({"admin", "services", "magpie", "settings"}, cbi("magpie"), _("设置"), 2, true)
end
