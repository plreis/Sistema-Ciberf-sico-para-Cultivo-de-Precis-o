#!/bin/sh
set -e

if [ -f /data/package.json ] && [ -z "$(ls -A /data/node_modules 2>/dev/null)" ]; then
  cd /data
  npm install --omit=dev
fi

cd /usr/src/node-red
exec ./entrypoint.sh "$@"
