#!/bin/sh
set -eu

panel_owner() {
    gdbus call --session --dest org.freedesktop.DBus \
        --object-path /org/freedesktop/DBus \
        --method org.freedesktop.DBus.GetNameOwner org.xfce.Panel 2>/dev/null
}

# On first login XFCE creates the default layout when the panel starts.
if ! xfconf-query -c xfce4-panel -p /panels >/dev/null 2>&1; then
    if ! panel_owner >/dev/null; then xfce4-panel & fi
    for attempt in $(seq 1 50); do
        if xfconf-query -c xfce4-panel -p /configver >/dev/null 2>&1; then break; fi
        sleep 0.2
    done
    xfconf-query -c xfce4-panel -p /panels >/dev/null
fi

previous_owner=$(panel_owner) || previous_owner=
layout=$(/usr/local/bin/codex-xfce-configure-panels)
if [ "$layout" = changed ] && [ -n "$previous_owner" ]; then
    # XFCE 4.20 can respawn before the old panel releases its bus name.
    xfce4-panel --quit
    for attempt in 1 2 3 4 5 6 7 8 9 10; do
        current_owner=$(panel_owner) || current_owner=
        if [ "$current_owner" != "$previous_owner" ]; then
            break
        fi
        sleep 0.2
    done
fi

# Recover sessions where the previous restart left no panel running.
if ! panel_owner >/dev/null; then
    exec xfce4-panel
fi
