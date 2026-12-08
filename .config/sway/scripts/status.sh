#!/bin/sh
# Barra de estado de swaybar: i3status (CPU, RAM, discos, load, red, temperatura,
# volumen, batería, hora) + "ahora suena".
#
# i3status genera el JSON de i3bar (protocolo i3bar) y este script le inyecta
# un bloque extra "music" con el reproductor MPRIS actual (playerctl).
# Si no hay reproductor o playerctl no está instalado, la barra sigue igual.

I3STATUS_CONF="$HOME/.config/i3status/config"
MUSIC_MAX=45

music_block() {
    command -v playerctl >/dev/null 2>&1 || return 1

    meta=$(playerctl metadata --format '{{status}}|{{artist}}|{{title}}' 2>/dev/null) || return 1
    status=${meta%%|*}
    rest=${meta#*|}
    artist=${rest%%|*}
    title=${rest#*|}

    [ "$status" = "Playing" ] || [ "$status" = "Paused" ] || return 1
    [ -n "$title" ] || return 1

    if [ -n "$artist" ]; then
        text="$artist - $title"
    else
        text="$title"
    fi
    text=$(printf '%s' "$text" | cut -c1-$MUSIC_MAX)

    if [ "$status" = "Playing" ]; then
        icon=$(printf '\363\260\220\212')   # U+F040A md-play
    else
        icon=$(printf '\363\260\217\244')   # U+F03E4 md-pause
    fi

    # Escapar para pango (&, <, >) y luego dejar que jq escape el JSON
    text=$(printf '%s' "$text" | sed 's/&/\&amp;/g; s/</\&lt;/g; s/>/\&gt;/g')

    jq -cn --arg text "$icon $text" \
        '{name:"music", markup:"pango", full_text:$text}'
}

i3status -c "$I3STATUS_CONF" | {
    IFS= read -r header
    IFS= read -r open
    printf '%s\n%s\n' "$header" "$open"

    while IFS= read -r line; do
        line=${line#,}   # i3status separa las actualizaciones con comas iniciales

        if music=$(music_block); then
            out=$(printf '%s' "$line" | jq -c --argjson m "$music" '[$m] + .' 2>/dev/null) \
                || out=$line
        else
            out=$line
        fi

        printf '%s,\n' "$out"
    done
}
