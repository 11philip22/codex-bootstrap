#!/usr/bin/python3
import re
from pathlib import Path

import gi

gi.require_version("Xfconf", "0")
from gi.repository import GLib, Xfconf

SHORTCUTS = (
    "xfce4-terminal-emulator.desktop",
    "xfce4-file-manager.desktop",
    "com.visualstudio.CodeOSS.desktop",
)


def launcher_source(channel, plugin_id):
    items = channel.get_arrayv(f"/plugins/plugin-{plugin_id}/items") or []
    if len(items) != 1:
        return None
    item = Path(items[0])
    if item.name in SHORTCUTS:
        return item.name

    # XFCE copies desktop entries to numbered files and records the original URI.
    directory = Path(GLib.get_user_config_dir()) / "xfce4/panel" / f"launcher-{plugin_id}"
    entry = GLib.KeyFile()
    try:
        entry.load_from_file(str(directory / item), GLib.KeyFileFlags.NONE)
        return Path(entry.get_string("Desktop Entry", "X-XFCE-Source")).name
    except GLib.Error:
        return None


def pin_launchers(channel, panel):
    prop = f"{panel}/plugin-ids"
    ids = channel.get_arrayv(prop) or []
    props = channel.get_properties("/") or {}
    types = {
        int(match[1]): value for path, value in props.items()
        if (match := re.fullmatch(r"/plugins/plugin-(\d+)", path))
    }
    used = set()
    for path in props:
        if path.endswith("/plugin-ids"):
            used.update(channel.get_arrayv(path))
    pinned = {launcher_source(channel, i): i for i in ids if types.get(i) == "launcher"}
    # Keep managed launchers available for repair unless another panel uses them.
    managed = {
        props.get(f"/plugins/plugin-{i}/codex-shortcut"): i for i in types
        if types[i] == "launcher" and (i in ids or i not in used)
    }
    next_id = max([0, *types, *used]) + 1
    index = next((i + 1 for i, plugin in enumerate(ids)
                  if types.get(plugin) in ("applicationsmenu", "whiskermenu")), 0)
    desired = ids.copy()
    for app in SHORTCUTS:
        if app in pinned:
            index = desired.index(pinned[app]) + 1
            continue
        plugin_id = managed.get(app)
        if plugin_id is None:
            plugin_id = next_id
            next_id += 1
            plugin = f"/plugins/plugin-{plugin_id}"
            if not (channel.set_string(plugin, "launcher")
                    and channel.set_string(f"{plugin}/codex-shortcut", app)):
                raise RuntimeError(f"Could not create launcher for {app}")
        if launcher_source(channel, plugin_id) != app:
            if not channel.set_arrayv(f"/plugins/plugin-{plugin_id}/items", [f"/usr/share/applications/{app}"]):
                raise RuntimeError(f"Could not set launcher target to {app}")
        if plugin_id not in desired:
            desired.insert(index, plugin_id)
        index = desired.index(plugin_id) + 1
    if desired == ids:
        return False
    if not channel.set_arrayv(prop, desired):
        raise RuntimeError(f"Could not add launchers to {panel}")
    return True


def configure():
    channel = Xfconf.Channel.get("xfce4-panel")
    panels = channel.get_arrayv("/panels") or []
    keep = []
    top = None
    for panel_id in panels:
        panel = f"/panels/panel-{panel_id}"
        position = channel.get_string(f"{panel}/position", "").split(";", 1)[0]
        if position != "p=10":  # XFCE's default bottom-center launcher panel
            keep.append(panel_id)
        if (top is None and position in ("p=2", "p=6", "p=9", "p=11")
                and channel.get_uint(f"{panel}/mode", 0) == 0):
            top = panel
    changed = pin_launchers(channel, top) if top else False
    if keep and keep != panels:
        if not channel.set_arrayv("/panels", keep):
            raise RuntimeError("Could not disable the bottom panel")
        changed = True
    return changed


if __name__ == "__main__":
    Xfconf.init()
    try:
        if configure():
            print("changed")
    finally:
        Xfconf.shutdown()
