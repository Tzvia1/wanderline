# Deploy Wanderline as a web app (free, ~5 minutes)

This repo is ready to deploy on **Streamlit Community Cloud** — it connects
straight to your GitHub repo. No servers, no Docker.

## 1. Create the new GitHub repository

1. Go to https://github.com/new
2. Name it (e.g. `wanderline`), keep it **Public** (required for the free
   Streamlit tier), and click **Create repository**.
   Don't add a README/.gitignore — the repo should start empty.

## 2. Push this project to it

From this folder (git is already initialized and committed):

```bash
git remote add origin https://github.com/YOUR_USERNAME/wanderline.git
git branch -M main
git push -u origin main
```

## 3. Deploy on Streamlit Community Cloud

1. Go to https://share.streamlit.io and sign in **with GitHub**.
2. Click **Create app** → **Deploy a public app from GitHub**.
3. Pick:
   - Repository: `YOUR_USERNAME/wanderline`
   - Branch: `main`
   - Main file path: `app.py`
4. Open **Advanced settings → Secrets** and paste:

   ```toml
   OPENAI_API_KEY = "sk-...your-real-key..."
   ```

5. Click **Deploy**. In ~2 minutes you'll get a public URL like
   `https://wanderline.streamlit.app` you can share with anyone.

## Demo mode (no API key)

To demo the UI without an OpenAI key, change one line near the top of
`app.py` before pushing:

```python
USE_FAKE_AGENT = True   # instead of reading the env var
```

This uses the built-in sample tour — great for a quick showcase.

## Updating the app

Just commit and `git push` — Streamlit Cloud redeploys automatically.

## Notes

- The free tier sleeps after inactivity; the first visit wakes it in ~30s.
- Your OpenAI key lives in Streamlit Secrets (server-side), never in the repo.
- `.streamlit/config.toml` holds the Wanderline theme (dark navy + lime).
