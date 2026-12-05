#!/usr/bin/env bash
cd "$(dirname "$0")" || exit 1
clear
echo ""
echo "   🎄  Stopping North Pole Connect..."
if docker compose version >/dev/null 2>&1; then docker compose down; else docker-compose down; fi
echo ""
echo "   ✅  Stopped. Nothing has been deleted —"
echo "       everything is safe in the 'data' folder."
echo ""
read -n 1 -s -r -p "   Press any key to close."
