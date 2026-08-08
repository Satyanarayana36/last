# Biryani Buddy — Rasa chatbot (single-service Render deployment)

Rasa server + custom action server run **in one container**: `start.sh` launches
the action server on port 5055 in the background and the Rasa HTTP API on `$PORT`.

## File layout

```
rasa-bot/
├── config.yml
├── domain.yml
├── credentials.yml        # enables the REST channel
├── endpoints.yml          # action server -> http://localhost:5055/webhook
├── data/
│   ├── nlu.yml
│   ├── rules.yml
│   └── stories.yml
├── actions/
│   ├── __init__.py
│   └── actions.py
├── requirements.txt
├── Dockerfile
├── start.sh
└── render.yaml
```

## 1. Test locally (optional but recommended)

```bash
cd rasa-bot
python3.10 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
rasa train
rasa run actions --port 5055 &          # terminal 1
rasa run --enable-api --cors "*" --port 5005   # terminal 2
```

Test:

```bash
curl -X POST http://localhost:5005/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender":"u1","message":"show me the menu"}'
```

Docker test (identical to Render):

```bash
docker build -t biryani-bot .
docker run -p 5005:5005 -e PORT=5005 biryani-bot
```

## 2. Push to GitHub

```bash
git init
git add .
git commit -m "Rasa restaurant chatbot"
git branch -M main
git remote add origin https://github.com/<you>/<repo>.git
git push -u origin main
```

Do **not** commit `models/` or `.rasa/` (see `.dockerignore` / `.gitignore`).

## 3. Deploy on Render

1. Render Dashboard → **New +** → **Web Service** → connect the GitHub repo.
2. **Language / Runtime:** `Docker`.
3. **Root Directory:** `rasa-bot` (leave blank if the bot files are at repo root).
4. **Dockerfile Path:** `./Dockerfile`.
5. **Instance Type:** start with **Free (512 MB)**. This project uses a
   lightweight non-TensorFlow NLU/policy pipeline and starts the SDK directly
   to stay within that limit. If your own future pipeline adds DIET/TED,
   upgrade to an instance with at least 2 GB RAM.
6. **Health Check Path:** `/version`
7. Create Web Service. First build takes ~10–15 min (installing Rasa + training).

You get a URL like `https://biryani-buddy-bot.onrender.com`.

Verify:

```bash
curl https://biryani-buddy-bot.onrender.com/           # -> Hello from Rasa: 3.6.20
curl -X POST https://biryani-buddy-bot.onrender.com/webhooks/rest/webhook \
  -H "Content-Type: application/json" \
  -d '{"sender":"u1","message":"hi"}'
```

## 4. Connect the Vercel frontend

```js
const RASA_URL = "https://biryani-buddy-bot.onrender.com/webhooks/rest/webhook";

async function sendMessage(text, senderId) {
  const res = await fetch(RASA_URL, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sender: senderId, message: text }),
  });
  return res.json(); // [{ recipient_id, text }, ...]
}
```

CORS is already open (`--cors "*"` in `start.sh`). Tighten it to your Vercel
domain in production by replacing `"*"` with `"https://your-site.vercel.app"`.

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| `unrecognized arguments: --interface` | Deploy the current `start.sh`; Rasa SDK 3.6 uses `SANIC_HOST=127.0.0.1`, not `--interface`. |
| Out of memory on 512 MB | Confirm `config.yml` has no DIET, TED, or ResponseSelector. If you add those TensorFlow components later, upgrade to at least 2 GB. |
| Bot replies but custom actions do nothing | Check logs for "Action server is up"; `endpoints.yml` must point to `http://localhost:5055/webhook`. |
| `No model found` | The Dockerfile trains at build time; make sure `models/` is in `.dockerignore` so a stale local model isn't copied. |
| CORS error in browser | Confirm `--cors "*"` and that you call `/webhooks/rest/webhook` with POST + JSON. |
| First request after idle is slow | Render spins down idle instances on lower tiers; use a paid always-on plan or ping `/` every 10 min. |
