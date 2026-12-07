#!/bin/sh
# Cambia el ancho de la master (columna izquierda) del workspace actual.
# Uso: master-resize.sh grow|shrink [cantidad en ppt]
action=${1:-grow}; amount=${2:-5}
master=$(swaymsg -t get_tree | jq '
  [.. | objects | select(.type=="workspace")
      | select([.. | objects | .focused?] | any)] | first
  | .nodes[0] // empty | [.. | objects | select(.type=="con" and (.nodes|length)==0)] | first | .id // empty')
[ -n "$master" ] && swaymsg -q "[con_id=$master] resize $action width $amount ppt"
