# 🎵 Vibra

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B)
![Ollama](https://img.shields.io/badge/AI-Ollama-orange)
![ChromaDB](https://img.shields.io/badge/Vector-ChromaDB-green)
![Spotify API](https://img.shields.io/badge/Data-Spotify-1DB954)
![Genius](https://img.shields.io/badge/Lyrics-Genius-FFFF00)

A **LLM-powered search engine** application that lets you search your Spotify "Liked Songs" library using natural language descriptions of vibes and emotions.

> **Stop searching by Genre. Start searching by _Vibe_ and _Meaning_.** > **100% Local & Private.**
<img width="1582" height="813" alt="Screenshot from 2026-01-03 09-49-37" src="https://github.com/user-attachments/assets/e88b6c04-8a76-4fe8-a97a-0cc42bf5a134" />

## ✨ Features

- 🎭 **AI-Powered Vibe Analysis**: Uses local LLM to generate semantic descriptions of your music
- 🔍 **Natural Language Search**: Find songs by describing the vibe you want
- 🎨 **Beautiful Streamlit UI**: Modern, responsive interface for browsing and searching
- 🔒 **100% Local & Private**: All AI processing happens on your machine
- 📊 **Rich Track Metadata**: View popularity, genres, and Spotify links
- 🎯 **Similarity Scores**: See how well each track matches your query

<img width="1889" height="869" alt="Screenshot from 2026-02-21 14-11-30" src="https://github.com/user-attachments/assets/59b8c2f1-792b-4ec9-8cd6-4b74462ac06e" />
<img width="1889" height="869" alt="Screenshot from 2026-02-21 14-12-49" src="https://github.com/user-attachments/assets/b738708c-9adc-4db2-b9e3-db5ea70d13c2" />

## 🧠 How it Works

Vibra syncs your Spotify liked songs, fetching track metadata and lyrics from Genius, then sends each track through a local LLM to generate a rich semantic description — something like _"an upbeat indie track with melancholic lyrics about lost love and nostalgia"_ or _"a high-energy dance anthem with empowering lyrics about self-confidence"_. Those descriptions are stored as vector embeddings in a local ChromaDB instance. When you search, your query goes through the same LLM for refinement, then finds the closest matching tracks by cosine similarity.

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12+ |
| UI | Streamlit |
| Data | Spotify Web API · Genius API |
| AI | Ollama — Llama 3.2 3B · nomic-embed-text |
| Vector DB | ChromaDB (local) |
| Backend | Pydantic · dependency-injector · pytest |

## 🚀 Quick Start

### Prerequisites

1. **Spotify App**

   - Create an app at [Spotify Dashboard](https://developer.spotify.com/dashboard)
   - Get your `CLIENT_ID` and `CLIENT_SECRET`

2. **Genius API**

   - Get a token from [Genius API Clients](https://genius.com/api-clients)

3. **Ollama**

   ```bash
   # Install Ollama
   curl -fsSL https://ollama.com/install.sh | sh

   # Pull required models
   ollama run llama3.2:3b
   ollama pull nomic-embed-text:v1.5
   ```

### Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/justmatias/vibra.git
   cd vibra
   ```

2. **Set up environment**

   ```bash
   # Copy environment template
   cp .env.sample .env

   # Edit .env with your credentials
   ```

3. **Install dependencies**

   ```bash
   # Using uv (recommended)
   uv sync
   ```

### Running the App

```bash
uv run poe dev
```

Open `http://127.0.0.1:8501` in your browser.

### Spotify account and local data

Each running Vibra instance serves one trusted local operator and one Spotify
account. Set `VIBRA_SPOTIFY_ACCOUNT_ID` in `.env` to the account's Spotify username
(the user ID in its Spotify profile link) and restart Vibra. The local browser can
restore that account from the on-disk login cache. Keep the app on loopback and
run separate instances for separate users.

Vibra stores the login cache and search index under `DATA_DIR/accounts/` in a
directory derived from the configured ID. If you are upgrading, the old shared
cache and index stay on disk. Their ownership is unknown, so sign in again and
sync your liked songs to build the account's index. Disconnect clears the saved
login and the current view. Clearing the library removes only the configured
account's indexed tracks.

## 🏗️ Architecture

```
vibra/
├── domain/           # Domain models (Track, SearchResult, etc.)
├── infrastructure/   # External integrations
│   ├── spotify/     # Spotify API client
│   ├── genius/      # Genius API client
│   ├── llm/         # Ollama LLM client
│   └── vectordb/    # ChromaDB repository
├── services/        # Business logic
│   ├── library_sync.py      # Sync and enrich tracks
│   ├── track_analysis.py    # AI vibe analysis
│   └── search.py            # Semantic search
├── injections/      # Dependency injection containers
├── ui/              # Streamlit interface
│   └── components/  # Reusable UI components
└── utils/           # Utilities (logging, settings)
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Rule checks

Pull request CI runs the full Rulepack check with the mstack Python and testing packs pinned in `.rulepack.toml` and `rulepack.lock`. Run the same check locally with `uvx rulepack@0.29.1 lint`.

Update the Rulepack release pins in the lint workflow, weekly maintenance workflow, and pre-commit config together. The hook updater leaves the Rulepack pin in place.

The weekly CI maintenance workflow checks for newer mstack releases. See [CI maintenance](CONTRIBUTING.md#ci-maintenance) for how it proposes the updates.

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.
