#!/usr/bin/env python3
"""Cicla el foco entre las ventanas del workspace actual en orden de pantalla
(master, luego el stack de arriba hacia abajo, luego las flotantes).

Uso: focus-cycle.py next|prev
"""
import json
import subprocess
import sys


def leaves(node):
    if not node.get("nodes") and node.get("type") in ("con", "floating_con"):
        return [node]
    out = []
    for child in node.get("nodes", []):
        out.extend(leaves(child))
    return out


def find_focused_ws(node):
    if node.get("type") == "workspace":
        stack = [node]
        while stack:
            n = stack.pop()
            if n.get("focused"):
                return node
            stack.extend(n.get("nodes", []) + n.get("floating_nodes", []))
        return None
    for child in node.get("nodes", []):
        ws = find_focused_ws(child)
        if ws:
            return ws
    return None


def main():
    step = -1 if len(sys.argv) > 1 and sys.argv[1] == "prev" else 1
    tree = json.loads(subprocess.check_output(["swaymsg", "-t", "get_tree"]))
    ws = find_focused_ws(tree)
    if not ws:
        return
    wins = leaves(ws)
    for f in ws.get("floating_nodes", []):
        wins.extend(leaves(f) if f.get("nodes") else [f])
    if len(wins) < 2:
        return
    idx = next((i for i, w in enumerate(wins) if w.get("focused")), -1)
    target = wins[(idx + step) % len(wins)]
    subprocess.run(["swaymsg", "-q", f"[con_id={target['id']}] focus"])


if __name__ == "__main__":
    main()
