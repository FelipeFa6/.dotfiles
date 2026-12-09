#!/bin/sh
# Alterna la ventana enfocada entre flotante y teselada y ajusta su borde:
# flotante -> sin borde (0 px), teselada -> borde "pixel 2".
#
# Se necesita esto porque default_floating_border solo se aplica a ventanas
# que nacen flotantes (diálogos), no a las que pasan a flotante después
# (ver sway(5)); y "border" sin criterios no es fiable por IPC.

set -eu

swaymsg >/dev/null 2>&1 || exit 0

tree() {
    swaymsg -t get_tree
}

id=$(tree | jq -r '.. | objects | select(.focused == true) | .id' | head -n1)
[ -n "$id" ] || exit 0

swaymsg floating toggle >/dev/null

floating=$(tree | jq -r --argjson id "$id" \
    '.. | objects | select(.id == $id) | .floating' | head -n1)

case "$floating" in
    user_on | auto_on) swaymsg "[con_id=$id] border none" >/dev/null ;;
    *)                 swaymsg "[con_id=$id] border pixel 2" >/dev/null ;;
esac
