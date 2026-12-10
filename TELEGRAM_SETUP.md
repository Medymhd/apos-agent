# 🤖 Apos Agent - Telegram Standalone Setup

**Created:** 2026-02-23  
**Status:** Ready for activation

---

## 📋 Configuration Summary

| Setting | Value |
|---------|-------|
| **Agent Name** | Apos |
| **Workspace** | `/home/medy/Documents/apos-agent` |
| **Telegram Bot** | Configured |
| **Bot Token** | `<REDACTED>` |
| **Chat ID** | `2083095236` |
| **Channel** | Telegram (standalone) |
| **Session Key** | `agent:apos:main` |

---

## 🚀 Quick Start Options

### Option 1: Manual Start (Testing)
```bash
cd /home/medy/Documents/apos-agent
./start.sh
```

### Option 2: Systemd Service (Production)
```bash
# Install service
sudo ln -s /home/medy/Documents/apos-agent/apos-agent.service /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Enable on boot
sudo systemctl enable apos-agent

# Start now
sudo systemctl start apos-agent

# Check status
sudo systemctl status apos-agent

# View logs
sudo journalctl -u apos-agent -f
```

### Option 3: Background Process (Simple)
```bash
cd /home/medy/Documents/apos-agent
nohup openclaw run --agent apos --channel telegram > logs/apos.log 2>&1 &
```

---

## 📱 How It Works

### Message Flow
```
You → Telegram Bot → Apos Agent → Response → You
```

### Separation from MAVA
| Aspect | MAVA | Apos |
|--------|------|------|
| **Workspace** | `/home/medy/.openclaw/workspace` | `/home/medy/Documents/apos-agent` |
| **Telegram Bot** | Your main bot | `8707014415:AAF...` |
| **Purpose** | QuantNexus, general tasks | Apos-specific tasks |
| **Session** | `agent:main:main` | `agent:apos:main` |
| **Memory** | Separate | Separate |

**No conflicts!** Each agent:
- Has its own workspace
- Uses its own bot token
- Maintains separate conversation history
- Runs independently

---

## 🧪 Testing

### 1. Start Apos
```bash
cd /home/medy/Documents/apos-agent
./start.sh
```

### 2. Send Test Message
On Telegram, message your Apos bot:
```
Hello Apos!
```

### 3. Expected Response
Apos should respond directly on Telegram (not through MAVA).

### 4. Check Logs
```bash
tail -f logs/apos.log
```

---

## 🔧 Troubleshooting

### Apos Not Responding

**Check if running:**
```bash
ps aux | grep -i "openclaw.*apos"
```

**Check logs:**
```bash
tail -100 /home/medy/Documents/apos-agent/logs/apos.log
```

**Test bot token:**
```bash
curl "https://api.telegram.org/bot<REDACTED>/getMe"
```

### Port Conflicts

If Apos needs API server on different port:
```bash
export PORT=8001
openclaw run --agent apos --channel telegram
```

### Memory Issues

If system runs low on RAM:
```bash
# Check memory
free -h

# Stop Apos if needed
sudo systemctl stop apos-agent

# Or reduce memory limit in service file
```

---

## 📊 Resource Allocation

### Recommended Limits
- **RAM:** 2GB max (configured in systemd)
- **CPU:** 50% max (configured in systemd)
- **Disk:** Workspace isolated, no conflicts

### Monitoring
```bash
# Real-time monitoring
htop

# Check Apos memory
ps aux | grep apos

# System memory
free -h
```

---

## 🔐 Security Notes

### Bot Token Security
- ✅ Token is in `.env` (not in Git)
- ✅ File permissions: `chmod 600 .env`
- ⚠️ Don't share token publicly
- ⚠️ Regenerate if compromised

### Chat ID
- ✅ Your Chat ID: `2083095236`
- ✅ Private chat only
- ✅ No group permissions needed

---

## 📝 File Locations

| File | Purpose |
|------|---------|
| `/home/medy/Documents/apos-agent/.env` | Environment config |
| `/home/medy/Documents/apos-agent/start.sh` | Startup script |
| `/home/medy/Documents/apos-agent/apos-agent.service` | Systemd service |
| `/home/medy/Documents/apos-agent/logs/apos.log` | Runtime logs |
| `/home/medy/.openclaw/agents/apos/sessions/sessions.json` | Session config |

---

## 🎯 Next Steps

1. **Test Manual Start:**
   ```bash
   cd /home/medy/Documents/apos-agent
   ./start.sh
   ```

2. **Send Test Message on Telegram**

3. **Verify Response**

4. **Set Up Systemd (Optional):**
   ```bash
   sudo ln -s /home/medy/Documents/apos-agent/apos-agent.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable apos-agent
   sudo systemctl start apos-agent
   ```

5. **Monitor:**
   ```bash
   sudo journalctl -u apos-agent -f
   ```

---

## 🤝 Cross-Agent Communication (Optional)

If MAVA and Apos need to collaborate:

### From MAVA to Apos
```bash
# MAVA can send messages to Apos's session
sessions_send --session agent:apos:main --message "Task: ..."
```

### From Apos to MAVA
```bash
# Apos can send messages to MAVA's session
sessions_send --session agent:main:main --message "Update: ..."
```

### Shared Memory (Read-Only)
Both agents can read from shared directories if needed:
```bash
/home/medy/.openclaw/workspace/memory/shared/
```

---

**Status:** ✅ Ready to Activate  
**Last Updated:** 2026-02-23 09:45 GMT+3
