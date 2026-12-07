#!/bin/sh
# random-wallpaper.sh - Elige una imagen al azar de ~/.local/share/wallpapers
# y la aplica como fondo de pantalla en sway.
#
# Uso:
#   random-wallpaper.sh [directorio]
#   WALLPAPER_DIR=/ruta/a/fondos random-wallpaper.sh

set -eu

WALL_DIR="${1:-${WALLPAPER_DIR:-$HOME/.local/share/wallpapers}}"

if [ ! -d "$WALL_DIR" ]; then
    echo "random-wallpaper: el directorio no existe: $WALL_DIR" >&2
    exit 1
fi

# Ignorar subdirectorios ocultos (p. ej. .git) y elegir una imagen al azar.
wallpaper=$(find "$WALL_DIR" -name '.*' -prune -o -type f \
    \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \
       -o -iname '*.webp' -o -iname '*.bmp' \) -print | shuf -n 1) || true

if [ -z "$wallpaper" ]; then
    echo "random-wallpaper: no se encontraron imágenes en $WALL_DIR" >&2
    exit 1
fi

swaymsg "output * bg \"$wallpaper\" fill"
