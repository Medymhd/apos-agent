#!/bin/bash
# Apos Agent - Standalone Gateway Instance
# Runs Apos with its own Gateway on separate port

set -e

cd /home/medy/Documents/apos-agent

echo "🤖 Starting Apos Standalone Gateway..."
echo "Workspace: $(pwd)"
echo "Time: $(date)"
echo ""

# Load environment
if [ -f ".env" ]; then
    echo "✅ Loading environment from .env..."
    export $(cat .env | grep -v '^#' | xargs)
fi

# Create apos-specific config
echo "📝 Creating apos-specific configuration..."

# Set up environment for separate gateway
export OPENCLAW_STATE_DIR=/home/medy/.openclaw-apos
export OPENCLAW_CONFIG_PATH=/home/medy/Documents/apos-agent/openclaw-apos.json
# TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID are loaded from .env above

# Create apos config if it doesn't exist
if [ ! -f "$OPENCLAW_CONFIG_PATH" ]; then
    cat > "$OPENCLAW_CONFIG_PATH" << CONFIGEOF
{
  "meta": {
    "lastTouchedVersion": "2026.2.21-2",
    "lastTouchedAt": "2026-02-23T09:00:00.000Z"
  },
  "env": {
    "TELEGRAM_BOT_TOKEN": "${TELEGRAM_BOT_TOKEN}",
    "ALIBABA_API_KEY": "${ALIBABA_API_KEY}"
  },
  "gateway": {
    "mode": "local",
    "bind": "loopback",
    "port": 19002
  },
  "channels": {
    "telegram": {
      "default": {
        "enabled": true,
        "token": "${TELEGRAM_BOT_TOKEN}"
      }
    }
  },
  "agent": {
    "default": "apos",
    "workspaces": {
      "apos": "/home/medy/Documents/apos-agent"
    }
  },
  "models": {
    "mode": "merge",
    "providers": {
      "alibaba": {
        "baseUrl": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        "apiKey": "${ALIBABA_API_KEY}",
        "api": "openai-completions"
      }
    }
  }
}
CONFIGEOF
    echo "✅ Created apos config at $OPENCLAW_CONFIG_PATH"
fi

echo ""
echo "🚀 Launching Apos Gateway on port 19002..."
echo "   Telegram Bot: configured from .env"
echo "   Chat ID: configured from .env"
echo ""

# Start gateway with apos config
/home/medy/.nvm/versions/node/v22.22.0/bin/openclaw gateway --port 19002

echo ""
echo "🛑 Apos Gateway stopped"
