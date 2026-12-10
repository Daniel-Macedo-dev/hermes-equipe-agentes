#!/bin/sh
# Linux counterpart of abrir_perfil.cmd: common launcher of a Hermes profile (tmux pane or Orca terminal).
# Usage: abrir_perfil.sh <profile> <board|""> [hermes args...]   e.g. abrir_perfil.sh lider-projeto-d projeto-d chat
# Reads or writes no credentials; only exports variables of its own process.
[ -n "$1" ] || { echo 'usage: abrir_perfil.sh <profile> <board|""> [hermes args]' >&2; exit 2; }
perfil=$1
board=$2
shift 2
export HERMES_HOME="${ORCH_HERMES_HOME:-$HOME/.hermes}"
export ORCA_HERMES_PANE="$ORCA_PANE_KEY" ORCA_HERMES_TAB="$ORCA_TAB_ID" ORCA_HERMES_WORKTREE="$ORCA_WORKTREE_ID"
export HERMES_KANBAN_BOARD="$board"
exec "${HERMES_EXE:-hermes}" -p "$perfil" "$@"
