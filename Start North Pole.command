#!/usr/bin/env bash
# Double-click this file to start North Pole Connect.
cd "$(dirname "$0")" || exit 1
clear
echo ""
echo "   🎄  North Pole Connect"
echo "   ─────────────────────────────────────────"
echo ""

if ! command -v docker >/dev/null 2>&1; then
  echo "   ❌  Docker isn't installed yet."
  echo ""
  echo "   Docker is the free program that runs this app."
  echo "   1. Go to:  https://www.docker.com/products/docker-desktop/"
  echo "   2. Download it, install it, and open it once."
  echo "   3. Wait for its whale icon to stop animating."
  echo "   4. Then double-click this file again."
  echo ""
  read -n 1 -s -r -p "   Press any key to close."
  exit 1
fi

if ! docker info >/dev/null 2>&1; then
  echo "   ⏳  Docker is installed but not running."
  echo ""
  echo "   Open Docker Desktop, wait for the whale icon to settle,"
  echo "   then double-click this file again."
  echo ""
  read -n 1 -s -r -p "   Press any key to close."
  exit 1
fi

# Docker Desktop ships "docker compose"; some Linux distros only have "docker-compose".
if docker compose version >/dev/null 2>&1; then DC="docker compose"
elif command -v docker-compose >/dev/null 2>&1; then DC="docker-compose"
else
  echo "   \xe2\x9d\x8c  Docker Compose is missing. Reinstall Docker Desktop."
  read -n 1 -s -r -p "   Press any key to close."; exit 1
fi

# Match Compose's own precedence: a shell variable beats .env, which beats the default.
PORT="${PORT:-$(grep -E '^PORT=' .env 2>/dev/null | cut -d= -f2 | tr -d '[:space:]')}"
PORT="${PORT:-8080}"

echo "   Starting up. The first time takes a minute or two —"
echo "   after that it's a few seconds."
echo ""
$DC up -d --build || { echo; echo "   ❌ Something went wrong above."; \
  read -n 1 -s -r -p "   Press any key to close."; exit 1; }

echo ""
printf "   Waiting for the elves"
for i in $(seq 1 60); do
  if curl -fsS -o /dev/null "http://localhost:${PORT}/" 2>/dev/null; then break; fi
  printf "."; sleep 1
done
echo ""
echo ""
echo "   ✅  Ready!  Open this on any device in your house:"
echo ""
echo "          http://localhost:${PORT}"
echo ""
IP="$(ipconfig getifaddr en0 2>/dev/null || hostname -I 2>/dev/null | awk '{print $1}')"
[ -n "$IP" ] && echo "       On a phone or tablet:  http://${IP}:${PORT}" && echo ""
echo "   It keeps running in the background, even after you close this."
echo "   To stop it, double-click \"Stop North Pole\"."
echo ""
( command -v open >/dev/null && open "http://localhost:${PORT}" ) 2>/dev/null || \
( command -v xdg-open >/dev/null && xdg-open "http://localhost:${PORT}" ) 2>/dev/null || true
read -n 1 -s -r -p "   Press any key to close this window."
