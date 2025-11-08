# Daytide

Daytide is an automated WhatsApp companion that messages you every morning at 10:30 AM, keeps the conversation going with contextual replies, and occasionally drops a short story. The backend is built with FastAPI, Twilio’s WhatsApp API, and a pluggable LLM layer (Gemini, OpenAI, Hugging Face, or a built-in rule engine). Persistent storage is handled via MongoDB, with a graceful in-memory fallback when MongoDB is unavailable.

## Repository Layout

```
.
├── backend/
│   ├── app.py                 # FastAPI application
│   ├── config.py              # Pydantic settings loaded from .env
│   ├── database.py            # MongoDB client with in-memory fallback
│   ├── scheduler_service.py   # APScheduler jobs (daily greeting & story)
│   ├── whatsapp_service.py    # Twilio WhatsApp integration
│   ├── llm_service.py         # Unified LLM provider wrapper
│   ├── gpt_service.py         # Thin adapter around llm_service (legacy import)
│   └── scripts/               # Utility scripts (see below)
├── frontend/                  # Placeholder for future UI work
├── env.template               # Copy to .env and fill in credentials
├── Procfile                   # Deployment command (Render/Railway/etc.)
├── requirements.txt
├── runtime.txt                # Python version hint for some PaaS hosts
└── run.py                     # Local entry point (`python run.py`)
```

### Utility Scripts

All helper commands live under `backend/scripts` and can be executed with `python -m`:

- `python -m backend.scripts.update_env` – interactively write values into `.env`.
- `python -m backend.scripts.fix_mongodb_uri` – URL-encode Atlas credentials and enforce TLS flags.
- `python -m backend.scripts.send_test_message` – send a quick WhatsApp message through Twilio.
- `python -m backend.scripts.format_phone` – format phone numbers for Twilio (E.164).
- `python -m backend.scripts.setup_env` – legacy helper to generate `.env` from prompts.
- `python -m backend.scripts.example_usage` – showcases service APIs (run as module and uncomment sections you want).

## Prerequisites

- Python 3.11+
- Twilio account with WhatsApp sandbox access (free trial works)
- MongoDB Atlas cluster (optional but recommended)
- Gemini / OpenAI / Hugging Face API key (optional; defaults to rule-based replies)

## Set Up

1. **Clone & install dependencies**
   ```bash
   git clone <repo-url>
   cd JoshChen
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   # source .venv/bin/activate   # macOS/Linux
   pip install -r requirements.txt
   ```

2. **Create your environment file**
   ```bash
   copy env.template .env        # Windows
   # cp env.template .env        # macOS/Linux
   ```
   Fill in the following keys:
   - `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN` – from the Twilio console
   - `TWILIO_WHATSAPP_FROM` – sandbox number (e.g. `whatsapp:+14155238886`)
   - `TWILIO_WHATSAPP_TO` – your WhatsApp number in E.164 (`whatsapp:+<country><number>`)
   - `MONGODB_URI` – Atlas connection string (`mongodb+srv://user:pass@cluster/...`)
   - `USER_TIMEZONE` / `DAILY_MESSAGE_*` – schedule configuration
   - Optional LLM API keys (`GEMINI_API_KEY`, `OPENAI_API_KEY`, etc.)

   > Tip: use `python -m backend.scripts.fix_mongodb_uri` if your MongoDB username/password contains special characters.

3. **Join the Twilio WhatsApp sandbox**
   - In Twilio Console open *Messaging → Try it out → Send a WhatsApp message*.
   - Send the displayed join code (e.g. `join closely-desert`) to the sandbox number from WhatsApp.
   - The opt-in expires after 24h of inactivity—send any message to the sandbox to “wake” it before testing.

4. **(Optional) Send a quick test message**
   ```bash
   python -m backend.scripts.send_test_message
   ```
   Twilio should return a message SID and you should see the message in WhatsApp within moments.

## Running Locally

```bash
python run.py
```

- The scheduler boots automatically and sends a greeting every day at `DAILY_MESSAGE_HOUR:DAILY_MESSAGE_MINUTE` in `USER_TIMEZONE`.
- When MongoDB is unreachable, the app logs a warning and stores conversations in-process (volatile but useful for quick tests).
- To send yourself a greeting immediately while the server is running, hit `POST /send-test`:
  ```bash
  curl -X POST http://localhost:8000/send-test
  ```

### Webhook & ngrok

Expose the local server so Twilio can reach `/webhook`:
```bash
ngrok http 8000
# Update the sandbox webhook URL to https://<ngrok-id>.ngrok.io/webhook
```

## Deployment Notes

- **Render / Railway**: point the build to `pip install -r requirements.txt` and start command to `uvicorn backend.app:app --host 0.0.0.0 --port $PORT`.
- **Any container/VM**: run `uvicorn backend.app:app --host 0.0.0.0 --port 8000` under a supervisor (systemd, pm2, etc.).
- **MongoDB**: allow the host’s outbound IP in Atlas Network Access. If SSL handshake errors persist, confirm your ISP/firewall permits TLS to Atlas endpoints.

## Configuration Highlights

| Setting | Description |
| ------- | ----------- |
| `LLM_PROVIDER` | `rule_based` (default), `gemini`, `openai`, or `huggingface` |
| `MONGODB_TLS_ALLOW_INVALID_CERTIFICATES` | Set to `true` only for debugging self-signed clusters |
| `TWILIO_WHATSAPP_FROM` | Sandbox number until Twilio approves a production sender |

## Frontend Roadmap

A UI is not shipped yet. The `frontend/` folder is reserved for future dashboards (conversation viewer, analytics, configuration UI). Feel free to remove it if you don’t need a frontend.

## Gotchas

- Twilio trial sandbox needs an inbound message from your number every 24 hours before it can deliver outbound messages.
- MongoDB credentials with special characters *must* be URL-encoded (`quote_plus`).
- Run helper scripts with `python -m backend.scripts.<name>` so Python resolves the `backend` package correctly.

Happy building! 🎉

