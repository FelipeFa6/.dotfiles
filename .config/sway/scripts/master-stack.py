#!/usr/bin/env python3
"""Layout estilo dwm (master/stack) para sway.

- 1 ventana: ocupa todo.
- 2+ ventanas: la primera (master) a la izquierda a toda la altura,
  el resto apiladas verticalmente en una columna a la derecha.
- Si se cierra la master, la primera del stack pasa a ser master.

Habla directamente con el socket IPC de sway (sin dependencias).
"""
import json
import os
import socket
import struct
import sys

MAGIC = b"i3-ipc"
HDR = struct.Struct("=6sII")
RUN_COMMAND, SUBSCRIBE, GET_TREE = 0, 2, 4


class IPC:
    def __init__(self, path):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.connect(path)

    def _recv_exact(self, n):
        buf = b""
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("sway IPC cerrado")
            buf += chunk
        return buf

    def send(self, msg_type, payload=""):
        data = payload.encode()
        self.sock.sendall(HDR.pack(MAGIC, len(data), msg_type) + data)

    def recv(self):
        _, length, msg_type = HDR.unpack(self._recv_exact(HDR.size))
        return msg_type, json.loads(self._recv_exact(length))

    def request(self, msg_type, payload=""):
        self.send(msg_type, payload)
        return self.recv()[1]


def leaves(node):
    if not node.get("nodes"):
        return [node]
    out = []
    for child in node["nodes"]:
        out.extend(leaves(child))
    return out


MARK = "_master_stack_tmp"


def is_leaf(node):
    return not node.get("nodes")


def workspaces(tree):
    for output in tree.get("nodes", []):
        for ws in output.get("nodes", []):
            if ws.get("type") == "workspace":
                yield ws


def run(cmd, command):
    cmd.request(RUN_COMMAND, command)
    return command


def move_after(cmd, con_id, target_id):
    """Mueve con_id justo después de target_id (en el contenedor de target)."""
    return run(cmd, f"[con_id={target_id}] mark --add {MARK}; "
                    f"[con_id={con_id}] move container to mark {MARK}; "
                    f"[con_id={target_id}] unmark {MARK}")


def to_stack_end(cmd, con_id, stack):
    """Mueve con_id al final de la columna del stack."""
    if is_leaf(stack):
        # El stack es una ventana suelta: envolverla en un contenedor vertical
        run(cmd, f"[con_id={stack['id']}] splitv")
        return move_after(cmd, con_id, stack["id"])
    last = [l for l in leaves(stack) if l["id"] != con_id][-1]
    return move_after(cmd, con_id, last["id"])


def layout_root(ws):
    """Contenedor que hace de raíz horizontal del layout.

    Si el workspace no es horizontal, sway envuelve sus hijos en un contenedor
    splith en vez de cambiar el layout del workspace: se baja por esa cadena
    de contenedores de un solo hijo para trabajar dentro de ella.
    """
    root = ws
    while len(root["nodes"]) == 1 and not is_leaf(root["nodes"][0]):
        child = root["nodes"][0]
        if root.get("layout") == "splith" and child.get("layout") != "splith":
            break  # p. ej. el stack solo tras cerrar la master
        root = child
    return root


def normalize_once(cmd, ws, new_id):
    """Aplica UN paso de corrección. Devuelve el comando ejecutado o None."""
    if ws.get("layout") in ("tabbed", "stacked"):
        return None  # respetar workspaces en tabbed/stacking
    tiled = leaves(ws) if ws["nodes"] else []
    if len(tiled) <= 1:
        return None
    root = layout_root(ws)
    if root.get("layout") in ("tabbed", "stacked"):
        return None
    top = root["nodes"]
    if root.get("layout") != "splith":
        # Usar una ventana hija directa para que el cambio sea sobre root
        direct = next((c for c in top if is_leaf(c)), top[0])
        return run(cmd, f"[con_id={direct['id']}] layout splith")

    master = tiled[0]
    if new_id is not None and master["id"] == new_id:
        master = tiled[1]

    # 1) La master debe estar sola en la columna izquierda.
    col0 = leaves(top[0])
    if [l["id"] for l in col0] != [master["id"]]:
        intruder = next(l for l in col0 if l["id"] != master["id"])
        if len(top) == 1:
            # Sacarla de la columna hacia la derecha
            return run(cmd, f"[con_id={intruder['id']}] move right")
        stack = next(c for c in top[1:] if c["id"] != intruder["id"])
        return to_stack_end(cmd, intruder["id"], stack)

    # 2) Solo una columna de stack a la derecha.
    if len(top) > 2:
        # El stack es la primera columna a la derecha que no sea solo la
        # ventana nueva; el resto de columnas se vuelcan al final del stack.
        stack = next((c for c in top[1:]
                      if [l["id"] for l in leaves(c)] != [new_id]), top[1])
        extra = next(c for c in top[1:] if c["id"] != stack["id"])
        return to_stack_end(cmd, leaves(extra)[0]["id"], stack)

    stack = top[1]
    # 3) El stack debe ser un contenedor vertical.
    if is_leaf(stack):
        return run(cmd, f"[con_id={stack['id']}] splitv")
    if stack.get("layout") != "splitv":
        return run(cmd, f"[con_id={stack['nodes'][0]['id']}] layout splitv")

    # 4) La ventana nueva va al final del stack.
    sl = leaves(stack)
    if new_id is not None and sl[-1]["id"] != new_id and \
            any(l["id"] == new_id for l in sl):
        return move_after(cmd, new_id, sl[-1]["id"])
    return None


def normalize(cmd, new_id=None):
    done = set()  # protección: nunca repetir el mismo comando
    for _ in range(12):
        tree = cmd.request(GET_TREE)
        changed = False
        for ws in workspaces(tree):
            nid = new_id if new_id is not None and \
                any(l["id"] == new_id for l in leaves(ws)) else None
            command = normalize_once(cmd, ws, nid)
            if command:
                if command in done:
                    return
                done.add(command)
                changed = True
                break
        if not changed:
            break
    if new_id is not None:
        cmd.request(RUN_COMMAND, f"[con_id={new_id}] focus")


def main():
    path = os.environ.get("SWAYSOCK")
    if not path:
        sys.exit("SWAYSOCK no definido: ejecutar dentro de sway")

    # Instancia única: al recargar sway (exec_always) reemplaza a la anterior.
    pidfile = os.path.join(os.environ.get("XDG_RUNTIME_DIR", "/tmp"),
                           "sway-master-stack.pid")
    try:
        with open(pidfile) as f:
            old = int(f.read().strip())
        with open(f"/proc/{old}/cmdline", "rb") as f:
            if b"master-stack.py" in f.read():
                os.kill(old, 15)
    except (OSError, ValueError):
        pass
    with open(pidfile, "w") as f:
        f.write(str(os.getpid()))

    events, cmd = IPC(path), IPC(path)
    events.request(SUBSCRIBE, json.dumps(["window"]))
    while True:
        _, ev = events.recv()
        change = ev.get("change")
        try:
            if change == "new":
                normalize(cmd, ev["container"]["id"])
            elif change == "floating" and ev["container"].get("type") == "con":
                # Volvió al tiling: se acomoda como ventana nueva
                normalize(cmd, ev["container"]["id"])
            elif change in ("close", "move", "floating"):
                normalize(cmd)
        except (KeyError, StopIteration, IndexError):
            pass


if __name__ == "__main__":
    try:
        main()
    except (ConnectionError, KeyboardInterrupt):
        pass  # sway se cerró
