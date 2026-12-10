# 🤖 TELEGRAM BOT SETUP FOR APOS

**Date:** 2026-02-23 12:03  
**Issue:** MAVA Bot is for another agent - need separate bot for APOS/Luna Vega  

---

## 🎯 CURRENT SITUATION:

**MAVA Bot** (@medyclawd_bot)
- Token: `<REDACTED>`
- Purpose: Other agent (NOT APOS)
- Status: Should be disconnected from APOS config

**APOS Bot** (Luna Vega)
- Token: **NEEDS TO BE CREATED**
- Purpose: APOS autonomous agent
- Status: Not yet configured

---

## ✅ STEP-BY-STEP: CREATE APOS TELEGRAM BOT

### **Step 1: Create New Bot in Telegram** (5 minutes)

1. **Open Telegram**
2. **Search for:** `@BotFather`
3. **Start chat** and send: `/newbot`
4. **BotFather will ask for:**
   - **Bot name:** `Luna Vega AI` (or `APOS Assistant`)
   - **Bot username:** `lunavega_ai_bot` (must end with 'bot', must be unique)

5. **BotFather will give you:**
   ```
   Use this token to access the HTTP API:
   1234567890:AAFpO8...your_token_here...xyz123
   ```

6. **Copy the token** - it looks like:
   ```
   <YOUR_BOT_TOKEN>
   ```

---

### **Step 2: Update APOS Configuration** (2 minutes)

Once you have the new token, I'll update the config to:

**Current (WRONG - MAVA Bot):**
```json
{
  "telegram": {
    "name": "MAVA Bot",
    "enabled": true,
    "dmPolicy": "pairing",
    "botToken": "<REDACTED>"
  }
}
```

**New (CORRECT - APOS Bot):**
```json
{
  "telegram": {
    "name": "Luna Vega AI",
    "enabled": true,
    "dmPolicy": "pairing",
    "botToken": "YOUR_NEW_TOKEN_HERE"
  }
}
```

---

### **Step 3: Restart Gateway** (1 minute)

After updating config:
```bash
openclaw gateway restart
```

---

### **Step 4: Pair Your Chat** (1 minute)

1. **Search for your new bot:** `@lunavega_ai_bot` (or whatever username you chose)
2. **Send:** `/start`
3. **Done!** ✅

---

## 🔧 WHAT I NEED FROM YOU:

**Please provide:**
1. ✅ New bot token from BotFather
2. ✅ Bot username you chose

**Then I'll:**
1. ✅ Update the configuration
2. ✅ Restart the gateway
3. ✅ Test sending you a message
4. ✅ Confirm everything works

---

## 📝 RECOMMENDED BOT SETTINGS:

**Bot Name:** `Luna Vega AI`  
**Username:** `lunavega_ai_bot` or `apos_luna_bot`  
**Description:** "Your autonomous AI assistant for Luna Vega operations"  
**About:** "APOS - Autonomous Persona Operating System"

**Commands to set up with BotFather:**
```
/start - Start conversation with APOS
/status - Check current tasks and progress
/train - LoRA training status
/launch - Luna Vega launch progress
/help - Show available commands
```

---

## 🆘 ALTERNATIVE OPTIONS:

### **Option A: Use Existing Token** (if you already have one)
If you already created a bot for APOS, just give me the token and I'll configure it.

### **Option B: Keep Using Webchat** (temporary)
We can continue using this webchat interface while you set up the bot.

### **Option C: Use Different Platform** (optional)
- Discord bot
- WhatsApp integration
- Email notifications
- SMS alerts

---

## ⚡ QUICK CONFIGURATION COMMAND:

Once you have the token, just reply with:
```
New bot token: <YOUR_BOT_TOKEN>
Bot username: @lunavega_ai_bot
```

And I'll handle the rest! ✅

---

## 📊 SEPARATION OF CONCERNS:

| Agent | Bot Name | Username | Token | Purpose |
|-------|----------|----------|-------|---------|
| **Other Agent** | MAVA Bot | @medyclawd_bot | 8322...8q-o | MAVA operations |
| **APOS** | Luna Vega AI | @lunavega_ai_bot | NEW TOKEN | Luna Vega + APOS |

**Two completely separate bots for two separate agents!** ✅

---

## 💡 PRO TIP:

Give your bot a personality that matches Luna Vega:
- Friendly but professional
- Emoji usage: 💜🧬✨
- Tone: Confident, proactive, results-oriented
- Signature: "— APOS 🤖"

---

**Ready when you are! Just create the bot with BotFather and share the token!** 🚀
