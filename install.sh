#!/usr/bin/env bash
# One step: ./install.sh   Needs a GPU with ray tracing (NVIDIA or AMD on Linux, Apple Silicon on a Mac), ffmpeg and about 3 GB of disk.
# ./install.sh --link   only adds the /make-3d-short command to the coding agents on this computer.
# Safe to run again. Everything stays in this folder, except the Vork renderer (~/.local) and the skill links.
set -euo pipefail; cd "$(dirname "$(readlink -f "$0")")"; export PATH="$HOME/.local/bin:$PATH"
say() { printf '\n== %s\n' "$*"; }
link() { mkdir -p "$(dirname "$2")"; if [ -e "$2" ] && [ ! -L "$2" ]; then echo "kept your own $2"; else ln -sfn "$1" "$2"; echo "$2"; fi; }
link_commands() {      # ~/.agents/skills: Codex, Antigravity, Gemini CLI, OpenCode, Copilot
  say "Command /make-3d-short for your coding agents"; S="$PWD/skills/make-3d-short"
  link "$S" "$HOME/.agents/skills/make-3d-short"
  if [ -d "$HOME/.claude" ]; then link "$S" "$HOME/.claude/skills/make-3d-short"; fi
  if [ -d "$HOME/.cursor" ]; then link "$S" "$HOME/.cursor/skills/make-3d-short"; fi
  if [ -d "$HOME/.config/opencode" ]; then link "$PWD/.opencode/commands/make-3d-short.md" "$HOME/.config/opencode/commands/make-3d-short.md"; fi
}
if [ "${1:-}" = --link ]; then link_commands; exit 0; fi
command -v curl >/dev/null || { echo "Install curl first."; exit 1; }
command -v ffmpeg >/dev/null || { echo "Install ffmpeg first: sudo apt install ffmpeg   or   brew install ffmpeg"; exit 1; }
say "Python"
if [ ! -x .venv/bin/python ]; then
  if command -v uv >/dev/null; then uv venv -q --python 3.12 .venv
  else P=""; for p in python3.12 python3.13 python3.11 python3.10 python3; do command -v $p >/dev/null && $p -c 'import sys; sys.exit(not (3,10) <= sys.version_info[:2] <= (3,13))' && { P=$p; break; }; done
    [ -n "$P" ] || { echo "Python 3.10 to 3.13 is needed. Easiest: install uv (https://docs.astral.sh/uv/), then run this again."; exit 1; }
    $P -m venv .venv; fi
fi
if command -v uv >/dev/null; then uv pip install -q --python .venv/bin/python -r requirements.txt; else .venv/bin/python -m pip install -q -r requirements.txt; fi
say "Vork renderer"
if ! command -v vork >/dev/null; then T=$(mktemp -d); curl -fsSL https://github.com/voyager-so/vork/releases/latest/download/install.sh -o "$T/install.sh"; VORK_SKIP_SETUP=1 VORK_NO_MODIFY_PATH=1 PREFIX="$HOME/.local" sh "$T/install.sh"; rm -rf "$T"; fi
vork --version
say "Voice and word timing models (about 1 GB, once)"
M="${FAST3D_MODELS:-models}"; mkdir -p "$M"; get() { [ -s "$M/$2" ] || { curl -fL --progress-bar --retry 3 -C - -o "$M/$2.part" "$1/$2"; mv "$M/$2.part" "$M/$2"; }; }
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0; A=sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8
get $K kokoro-v1.0.onnx; get $K voices-v1.0.bin
[ -s "$M/$A/tokens.txt" ] || { get https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models $A.tar.bz2; tar -xjf "$M/$A.tar.bz2" -C "$M"; rm -f "$M/$A.tar.bz2"; }
link_commands
say "Self-test"
./short doctor
echo; echo "Ready. Try: ./short make popcorn   or in your coding agent: /make-3d-short why popcorn pops   (Codex: \$make-3d-short ...)"
