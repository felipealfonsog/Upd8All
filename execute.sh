#!/bin/bash

#*************************************
# Upd8All : is a multi-platform package 
# updater tool that streamlines the process 
# of keeping packages updated on Arch Linux.
#*************************************
# Developed and engineered by 
# Felipe Alfonso Gonzalez <f.alfonso@res-ear.ch>
# Computer Science Engineer
# Chile
#*************************************


echo "


░█─░█ █▀▀█ █▀▀▄ ▄▀▀▄ ─█▀▀█ █── █── 
░█─░█ █──█ █──█ ▄▀▀▄ ░█▄▄█ █── █── 
─▀▄▄▀ █▀▀▀ ▀▀▀─ ▀▄▄▀ ░█─░█ ▀▀▀ ▀▀▀


  ╔═══════════════════════════════════════╗
  ║                                       ║
  ║   ~ Upd8All ~                         ║
  ║   Developed with ❤️ by                 ║
  ║   Felipe Alfonso González L.          ║
  ║   Computer Science Engineer           ║
  ║   Chile                               ║
  ║                                       ║
  ║   Contact: f.alfonso@res-ear.ch       ║
  ║   Licensed under BSD v3               ║
  ║   GitHub: github.com/felipealfonsog   ║
  ║   LinkedIn:                           ║
  ║   linkedin.com/in/felipealfonsog      ║
  ║                                       ║
  ╚═══════════════════════════════════════╝


"

# Welcome and program details
echo "Welcome to the Upd8All Updater"
echo "======================================="
echo "Description:  is a multi-platform package updater tool that streamlines the process of keeping packages updated on Arch Linux."
echo "Creator: Felipe Alfonso Gonzalez - github.com/felipealfonsog - f.alfonso@res-ear.ch"
echo "License: BSD v3 (Restrictive)"
echo "***************************************************************************"
echo ""

PYTHON_URL="https://raw.githubusercontent.com/felipealfonsog/Upd8All/refs/heads/main/src/upd8all_updater.py"
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)" || exit 1
PYTHON_SCRIPT="$SCRIPT_DIR/src/upd8all_updater.py"

if ! command -v python3 >/dev/null; then
    echo "Error: Python 3 is required." >&2
    exit 1
fi

read -r -p "Do you want to run the update script? (y/n): " choice || exit 1
case "$choice" in
    y|Y) ;;
    n|N) echo "Update script cancelled."; exit 0 ;;
    *) echo "Invalid choice. Please enter 'y' or 'n'." >&2; exit 1 ;;
esac

if [[ ! -f "$PYTHON_SCRIPT" ]]; then
    PYTHON_SCRIPT="$(mktemp)" || exit 1
    trap 'rm -f -- "$PYTHON_SCRIPT"' EXIT
    echo "Downloading $PYTHON_URL"
    if ! curl -fsSL --proto '=https' --max-time 60 -o "$PYTHON_SCRIPT" "$PYTHON_URL" || [[ ! -s "$PYTHON_SCRIPT" ]]; then
        echo "Error: Could not download the updater." >&2
        exit 1
    fi
fi

python3 -u "$PYTHON_SCRIPT"
