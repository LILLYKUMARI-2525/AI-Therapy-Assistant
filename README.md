# AI Therapy Assistant

An explainable, multimodal AI therapy assistant that responds in **therapeutic format** — emotional validation, reflection, and gentle guidance — rather than interrogative Q&A.

## Features

| Pillar | Implementation |
|--------|----------------|
| **Explainable AI** | Every response includes mood detection, fusion weights, strategy, agent, and safety assessment |
| **Multimodal** | Text + voice tone + facial expression + physiological signals (heart rate, stress) |
| **Personalized agents** | 4 therapy styles: Supportive, CBT, Mindfulness, Person-Centered |
| **Ethical safety** | Crisis keyword detection, elevated-risk handling, crisis resources |
| **Domain expansion** | Therapy, Education, Law (ethical support), Decision-making modes |

## Project Structure

```
AI-Therapy-Assistant/
├── backend/              # Flask API + production server
├── frontend/             # HTML, CSS, JavaScript UI
├── Dockerfile            # Container deployment
├── render.yaml           # One-click Render deploy
└── README.md
```

## Local Development

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser (serves both UI and API).

---

## Deployment (Production)

The app deploys as **one service**: Flask serves the API and the frontend from a single URL.

### Option 1: Render (recommended — free tier)

1. Push this project to **GitHub**.
2. Go to [render.com](https://render.com) → **New** → **Blueprint**.
3. Connect your GitHub repo — Render reads `render.yaml` automatically.
4. Click **Apply** — deploy takes ~2–5 minutes.
5. Your live URL will look like: `https://ai-therapy-assistant-xxxx.onrender.com`

**Manual Render setup** (without Blueprint):

| Setting | Value |
|---------|-------|
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120` |
| Health Check Path | `/api/health` |

> **Note:** Free Render services spin down after inactivity. First visit may take 30–60 seconds to wake up.

### Option 2: Docker (any cloud — AWS, Azure, Railway, Fly.io)

```bash
# Build
docker build -t ai-therapy-assistant .

# Run locally
docker run -p 8000:8000 ai-therapy-assistant
```

Open **http://localhost:8000**

Push the image to Docker Hub / AWS ECR / GitHub Container Registry and deploy on your cloud provider.

### Option 3: Railway

1. Push to GitHub.
2. Go to [railway.app](https://railway.app) → **New Project** → **Deploy from GitHub**.
3. Set **Root Directory** to `backend`.
4. Railway auto-detects Python; set start command:
   ```
   gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
   ```

### Environment Variables (optional)

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | `5000` | Server port (set automatically on Render/Railway) |
| `FLASK_DEBUG` | `false` | Set `true` only for local debugging |
| `ALLOWED_ORIGINS` | localhost URLs | Comma-separated CORS origins |

Copy `.env.example` to `.env` for local overrides.

---

## API

**GET** `/api/health` — health check for deployment

**POST** `/api/chat`

```json
{
  "text": "I feel anxious about my exams",
  "user_id": "user_123",
  "agent": "cbt",
  "domain": "education",
  "voice": { "tone": "trembling" },
  "facial": { "expression": "fear", "confidence": 0.8 },
  "physio": { "heart_rate": 95, "stress_level": 0.7 }
}
```

## Therapy vs Question Format

The engine deliberately avoids responses like *"How does that make you feel?"* Instead it uses:

- **Validation** — "I hear the weight in what you're sharing…"
- **Reflection** — Mirrors the user's own words back with empathy
- **Guidance** — Actionable coping statements, not interrogatives
- **Affirmation** — Closing support without demanding a reply

## Disclaimer

This is an academic/educational project. It is **not** a substitute for licensed mental health professionals. In crisis, call **988** (US) or your local emergency line.
