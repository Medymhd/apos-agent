# 🔧 FIX TELEGRAM ROUTING TO APOS

**Problem:** Telegram messages go to "main" agent instead of "apos"  
**Symptom:** You can receive from Luna Vega bot, but your replies go to wrong agent  

---

## 🎯 SOLUTION: BIND TELEGRAM TO APOS AGENT

### **Option 1: Use Agent-Specific Session (RECOMMENDED)**

When you message the bot, specify you want to talk to APOS:

**In Telegram, start your message with:**
```
@apos [your message]
```

Or use the command:
```
/agent apos
[your message]
```

This tells OpenClaw to route your message to the APOS agent.

---

### **Option 2: Configure Default Agent for Telegram**

We need to set APOS as the default agent for Telegram channel.

**Method A: Using OpenClaw CLI**

Run this command:
```bash
openclaw config set channels.telegram.defaultAgent apos
```

Then restart gateway:
```bash
openclaw gateway restart
```

**Method B: Manual Config Edit**

1. Open: `~/.openclaw/openclaw.json`
2. Find the telegram section:
```json
"telegram": {
  "name": "Luna Vega AI",
  "enabled": true,
  "dmPolicy": "pairing",
  "botToken": "<REDACTED>",
  ...
}
```

3. Add the defaultAgent line:
```json
"telegram": {
  "name": "Luna Vega AI",
  "enabled": true,
  "dmPolicy": "pairing",
  "botToken": "<REDACTED>",
  "defaultAgent": "apos",
  ...
}
```

4. Save and restart:
```bash
openclaw gateway restart
```

---

### **Option 3: Create Agent-Specific Bot Token (ADVANCED)**

Create a separate Telegram bot just for APOS:

1. Talk to @BotFather
2. Create new bot: `/newbot`
3. Name: "APOS Assistant"
4. Username: "apos_assistant_bot"
5. Get the token
6. Configure in APOS agent config

This ensures messages ONLY go to APOS.

---

## ✅ QUICK TEST

After applying the fix:

1. Send message to @AposLunaVega_bot on Telegram
2. Check gateway logs:
```bash
journalctl --user -u openclaw-gateway.service -f | grep apos
```
3. You should see "agent:apos" in the logs, not "agent:main"

---

## 🚀 RECOMMENDED: APPLY OPTION 2 NOW

**Quick 2-step fix:**

**Step 1:** Run this command:
```bash
openclaw config set channels.telegram.defaultAgent apos
```

**Step 2:** Restart gateway:
```bash
openclaw gateway restart
```

**Step 3:** Test by sending message to bot on Telegram

You should now get responses from APOS! ✅

---

## 📝 WHY THIS HAPPENS

OpenClaw supports multiple agents (main, apos, nms, etc.). By default, all incoming messages go to "main" agent unless:
- You specify a different agent (@apos)
- The channel is bound to a specific agent
- There's session affinity (continuing existing conversation)

Since Telegram wasn't bound to APOS, messages went to main by default.

---

## 💡 ALTERNATIVE: USE WEBCHAT FOR APOS

While we fix Telegram, you can continue chatting with APOS via:
- This webchat interface (what we're using now)
- Direct session commands

Telegram will work for receiving notifications, just not for two-way chat until we fix the routing.

---

**Apply Option 2 and test! Let me know if messages are now reaching APOS!** 🚀

— APOS 🤖
