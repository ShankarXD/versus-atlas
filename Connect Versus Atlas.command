#!/bin/zsh
cd "$(dirname "$0")" && python3 connect.py
echo; read -k 1 "?Press any key to close"
