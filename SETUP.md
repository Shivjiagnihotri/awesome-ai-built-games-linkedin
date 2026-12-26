# Setup & Deployment Guide

Follow these steps to publish this repository to GitHub and enable the daily self-updating pipeline—**no API keys or GitHub Secrets required**.

## 1. Create & Push the GitHub Repository

1. Create a new public repository on GitHub (for example, `awesome-ai-built-games-linkedin`).
2. From your local project directory, initialize Git and push to `main`:

```bash
git init -b main
git add .
git commit -m "feat: initialize awesome AI-built games repository with 31 seed entries"
git remote add origin https://github.com/<YOUR_USERNAME>/awesome-ai-built-games-linkedin.git
git push -u origin main
```

## 2. Enable GitHub Actions Write Permissions

The workflow needs permission to commit updates to `data/games.json` and `README.md`:

1. Open your repository on GitHub.
2. Go to **Settings** → **Actions** → **General**.
3. Under **Workflow permissions**, select **Read and write permissions**.
4. Click **Save**.

## 3. How Keyless Discovery Works

[`scripts/update_games.py`](scripts/update_games.py) uses:
- **`ddgs`** (free, keyless DuckDuckGo/metasearch client) with a polite 5-second delay between queries (`SEARCH_DELAY_SECONDS=5`).
- **Google News RSS** (`https://news.google.com/rss/search`) as an automatic fallback.
- **Direct LinkedIn post & `lnkd.in` link resolution**, filtering out non-game domains/blogs and verifying live HTTP `200`–`399` status before adding any entry.

It searches across free hosting platforms commonly used for AI-built games (`vercel.app`, `netlify.app`, `onrender.com`, `github.io`, `pages.dev`, `claudepages.dev`, `chatgpt.site`, `replit.app`, `lovable.app`, `itch.io`, `fly.dev`, `railway.app`, `web.app`, `hf.space`, `glitch.me`, etc.).

## 4. Trigger Your First Manual Run

1. Go to the **Actions** tab in your GitHub repository.
2. Select **Daily Update AI-Built Games** in the left sidebar.
3. Click **Run workflow** → **Run workflow** (on branch `main`).
4. Watch the logs: if any new live, verified games are found, the workflow will automatically commit and push them to `main` with the message `chore: daily update of AI-built games list`.

## 5. Running Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Render README.md from data/games.json without searching
python scripts/update_games.py --render-only

# Dry run (discovers and verifies live URLs without modifying files)
python scripts/update_games.py --dry-run

# Full run (updates data/games.json and README.md)
python scripts/update_games.py
```
