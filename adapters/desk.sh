#!/bin/bash
set -e
unset WAYLAND_DISPLAY GTK_IM_MODULE QT_IM_MODULE XMODIFIERS
folder=$(mktemp -d)
chmod 700 "$folder"
trap 'kill $sway $screen 2>/dev/null; wait $sway $screen 2>/dev/null || true; rm -rf "$folder"' EXIT
Xvfb -displayfd 3 -screen 0 1100x750x24 -nolisten tcp 3> "$folder/display" > "$folder/screen" 2>&1 &
screen=$!
for _ in $(seq 100); do [ -s "$folder/display" ] && break; sleep 0.1; done
export DISPLAY=:$(cat "$folder/display") LC_ALL=en_US.UTF-8
export XDG_RUNTIME_DIR=$folder WLR_BACKENDS=x11 WLR_RENDERER=pixman
printf '%s\n' 'xwayland disable' 'input * xkb_layout us' 'bar mode invisible' 'default_border none' "exec touch $folder/ready" > "$folder/config"
sway -c "$folder/config" > "$folder/log" 2>&1 &
sway=$!
for _ in $(seq 100); do [ -e "$folder/ready" ] && break; sleep 0.1; done
export WAYLAND_DISPLAY=$(ls "$folder" | grep -E '^wayland-[0-9]+$' | head -1) SWAYSOCK=$(ls "$folder"/sway-ipc.* | head -1)
export GDK_BACKEND=wayland QT_QPA_PLATFORM=wayland MOZ_ENABLE_WAYLAND=1
xdotool windowfocus "$(xdotool search --name '.*' | tail -1)"
"$@"
