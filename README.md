# apos-agent

APOS — autonomous agent workspace for running a digital life: social media, content, outreach, and monetization automation.

## Structure

- `scripts/` — image generation, ML selection, LoRA training, and content pipelines
- `docs/` — setup and reference guides
- `apos-telegram-bot.py` — Telegram control bot
- `start-standalone.sh` — standalone gateway launcher

## Setup

1. Copy `.env.example` to `.env` and fill in your credentials (never commit `.env`).
2. Install dependencies used by the scripts you intend to run.
3. Start the agent: `./start-standalone.sh`

## Secrets

All credentials are read from environment variables / `.env`. `.env`, `memory/`, model weights, datasets, and logs are git-ignored.
