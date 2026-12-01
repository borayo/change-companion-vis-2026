#!/bin/zsh
cd -- "${0:A:h}" || exit 1
if command -v python3 >/dev/null 2>&1; then
  python3 run.py
elif command -v node >/dev/null 2>&1; then
  open http://127.0.0.1:4173
  node server.mjs
else
  print 'Install Python 3 or Node.js 18+ to run this local app.'
  read '?Press Enter to close.'
fi
