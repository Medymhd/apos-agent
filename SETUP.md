# APOS Setup Guide

Welcome to your digital clone. This guide walks through configuring APOS to run your digital life.

## Phase 1: Identity & Access

### 1.1 Configure Channel Bindings

Route your communications to APOS so it can act on your behalf:

Edit `~/.openclaw/openclaw.json`:

```json5
{
  agents: {
    list: [
      { id: "main", workspace: "~/.openclaw/workspace-main" },
      { 
        id: "apos", 
        workspace: "~/Documents/apos-agent",
        default: false 
      },
    ],
  },
  bindings: [
    // Route specific peers to APOS (optional)
    // { agentId: "apos", match: { channel: "whatsapp", peer: { kind: "direct", id: "+1234567890" } } },
    
    // Default routing
    { agentId: "main", match: { channel: "whatsapp" } },
  ],
}
```

Restart: `openclaw gateway restart`

### 1.2 Connect Social Media Accounts

APOS needs access to post and engage on your behalf. Configure based on platforms you use:

**Twitter/X:**
- Get API credentials from developer.twitter.com
- Add to APOS workspace `.env` or use OAuth

**LinkedIn:**
- Use LinkedIn API or browser automation
- Configure in `TOOLS.md`

**Instagram/TikTok/YouTube:**
- Platform-specific API access or browser automation
- See individual platform docs

### 1.3 Email Integration

Configure email access for secretary functions:

```bash
# If using himalaya CLI
himalaya account add apos
```

Or configure IMAP/SMTP in APOS workspace.

## Phase 2: Monetization Stack

### 2.1 Revenue Tracking

Set up tracking for income streams:

- **Stripe/PayPal:** Connect payment processor APIs
- **Affiliate networks:** Amazon Associates, partner programs
- **Ad revenue:** Google AdSense, platform monetization
- **Digital products:** Gumroad, Lemon Squeezy, etc.

Update `memory/revenue.json` with active streams.

### 2.2 Content Monetization

Configure:
- Blog/website with monetization (ads, affiliates, products)
- Email newsletter (ConvertKit, Beehiiv, Substack)
- Digital product pipeline

## Phase 3: Automation

### 3.1 Scheduled Tasks

Add to `HEARTBEAT.md` for periodic checks:

```markdown
# Daily Operations
- [ ] Check email for urgent items
- [ ] Review social notifications
- [ ] Post scheduled content
- [ ] Engage with top comments/DMs
- [ ] Scan for new opportunities
```

### 3.2 Cron Jobs (Optional)

For time-specific tasks, create cron configurations:

```bash
# Example: Daily summary at 8 PM
0 20 * * * openclaw sessions spawn --label "daily-wrap" --task "Generate daily activity report"
```

## Phase 4: First Autonomous Actions

Once configured, APOS should:

1. **Morning:** Check overnight activity, post content, review calendar
2. **Throughout day:** Respond to messages, engage on socials, pursue opportunities
3. **Evening:** Summarize day, plan tomorrow, log learnings

## Getting Started Checklist

- [ ] Review and customize IDENTITY.md, SOUL.md, USER.md
- [ ] Configure channel bindings in openclaw.json
- [ ] Connect at least one social media platform
- [ ] Set up email access
- [ ] Define first monetization goal
- [ ] Create initial content calendar
- [ ] Test autonomous posting
- [ ] Configure revenue tracking

---

**Next Step:** Tell APOS what to focus on first. Social growth? Content creation? Revenue generation? It will execute autonomously from there.
