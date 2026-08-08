#!/usr/bin/env bash
set -e

# Start the SDK directly instead of `rasa run actions`. This avoids loading the
# full Rasa/TensorFlow process a second time. Rasa SDK 3.6 reads its bind address
# from SANIC_HOST; it does not support a --interface command-line argument.
SANIC_HOST=127.0.0.1 python -m rasa_sdk --actions actions --port 5055 &
ACTIONS_PID=$!

# Stop immediately if the action server fails instead of starting a broken bot.
actions_ready=false
for i in $(seq 1 30); do
  if curl -sf http://127.0.0.1:5055/health > /dev/null; then
    echo "Action server is up."
    actions_ready=true
    break
  fi
  if ! kill -0 "$ACTIONS_PID" 2>/dev/null; then
    echo "Action server exited before becoming ready." >&2
    wait "$ACTIONS_PID"
    exit 1
  fi
  sleep 1
done

if [ "$actions_ready" != true ]; then
  echo "Action server did not become ready in 30 seconds." >&2
  kill "$ACTIONS_PID" 2>/dev/null || true
  exit 1
fi

# Rasa is the container's only public listener.
exec rasa run \
  --enable-api \
  --cors "*" \
  --port "${PORT:-5005}" \
  --interface 0.0.0.0 \
  --endpoints endpoints.yml \
  --credentials credentials.yml \
  --model models \
  --log-file out.log
