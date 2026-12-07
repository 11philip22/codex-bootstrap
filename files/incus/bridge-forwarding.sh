#!/bin/sh
set -eu

exec 9>>/run/incus-bridge-forwarding.lock
flock 9

if ! iptables -w -S INCUS-FORWARD >/dev/null 2>&1; then
    iptables -w -N INCUS-FORWARD
    echo changed
fi

ensure_rule() {
    if ! iptables -w -C "$@" 2>/dev/null; then
        iptables -w -A "$@"
        echo changed
    fi
}

ensure_rule INCUS-FORWARD -i incusbr0 -j ACCEPT
ensure_rule INCUS-FORWARD -o incusbr0 -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
ensure_rule FORWARD -j INCUS-FORWARD
