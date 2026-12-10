#!/bin/bash
# Apos Agent - Standalone Startup Script
# Runs Apos as an independent OpenClaw agent

set -e

cd /home/medy/Documents/apos-agent

echo "🤖 Starting Apos Agent..."
echo "Workspace: $(pwd)"
echo "Time: $(date)"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "✅ Activating virtual environment..."
    source venv/bin/activate
fi

# Check for .env file
if [ -f ".env" ]; then
    echo "✅ Loading environment from .env..."
    export $(cat .env | grep -v '^#' | xargs)
fi

# Start OpenClaw with apos agent
echo "🚀 Launching Apos on Telegram..."
echo ""

# Run OpenClaw with apos agent configuration
# --agent apos: Uses apos agent config
# --channel telegram: Listens to Telegram
/home/medy/.nvm/versions/node/v22.22.0/bin/openclaw agent apos --channel telegram

echo ""
echo "🛑 Apos stopped"
