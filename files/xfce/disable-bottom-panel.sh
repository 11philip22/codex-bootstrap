#!/bin/sh
set -eu

channel=xfce4-panel
panels=$(xfconf-query -c "$channel" -p /panels)
panel_ids=$(printf '%s\n' "$panels" | awk '/^[0-9]+$/')
removed=false

panel_owner() {
    gdbus call --session --dest org.freedesktop.DBus \
        --object-path /org/freedesktop/DBus \
        --method org.freedesktop.DBus.GetNameOwner org.xfce.Panel 2>/dev/null
}

# XFCE's default bottom launcher panel uses the bottom-center position (10).
set --
for panel_id in $panel_ids; do
    position=$(xfconf-query -c "$channel" -p "/panels/panel-$panel_id/position")
    case "$position" in
        'p=10;'*) removed=true ;;
        *) set -- "$@" -t int -s "$panel_id" ;;
    esac
done

# Preserve the remaining panels and leave the launcher's settings available.
previous_owner=$(panel_owner) || previous_owner=
if [ "$removed" = true ] && [ "$#" -gt 0 ]; then
    xfconf-query -c "$channel" -p /panels --force-array "$@"
    if [ -n "$previous_owner" ]; then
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
fi

# Recover sessions where the previous restart left no panel running.
if ! panel_owner >/dev/null; then
    exec xfce4-panel
fi
