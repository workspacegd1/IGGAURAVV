# ✅ DEPLOYMENT CHECKLIST

## Before Deployment

### Prerequisites
- [ ] Telegram account
- [ ] Instagram account (test account recommended first)
- [ ] Railway account (free): railway.app
- [ ] Node.js installed (for Railway CLI)

### Bot Token Setup
- [ ] Message @BotFather on Telegram
- [ ] Create new bot with /newbot
- [ ] Save bot token (looks like: 1234567890:ABC...)
- [ ] Set bot username
- [ ] Optional: Set bot profile picture with /setuserpic

### Instagram Account Preparation
- [ ] Use strong password
- [ ] Disable 2FA temporarily (or use app password)
- [ ] Login from same device/IP you'll deploy from
- [ ] Complete any pending challenges
- [ ] Test account recommended for first deployment

## Deployment Steps

### Railway Setup
- [ ] Create Railway account
- [ ] Install Railway CLI: `npm i -g @railway/cli`
- [ ] Login: `railway login`
- [ ] Verify login successful

### Deploy Bot
- [ ] Navigate to bot folder: `cd ig_viral_bot`
- [ ] Initialize Railway: `railway init`
- [ ] Deploy: `railway up`
- [ ] Wait for deployment (1-2 minutes)

### Environment Variables
- [ ] Open Railway dashboard
- [ ] Go to Variables tab
- [ ] Add TELEGRAM_BOT_TOKEN
- [ ] Add INSTAGRAM_USERNAME
- [ ] Add INSTAGRAM_PASSWORD
- [ ] Verify all 3 variables set correctly
- [ ] Redeploy if needed

### Verify Deployment
- [ ] Check logs: `railway logs`
- [ ] Look for: "🤖 BOT STARTED"
- [ ] No error messages in logs
- [ ] Bot shows online in Telegram

## Testing

### Basic Functionality
- [ ] Open Telegram
- [ ] Search for your bot
- [ ] Send: /start
- [ ] Receive welcome message
- [ ] Check stats show 0 posts

### Manual Post Test
- [ ] Copy any Instagram reel link
- [ ] Send link to bot
- [ ] Select category
- [ ] Wait for download
- [ ] Verify post successful on Instagram
- [ ] Check post appears on your profile

### Autopilot Test
- [ ] Send: /find
- [ ] Select category (e.g., Viral)
- [ ] Wait for content to be found
- [ ] Send: /queue
- [ ] Verify queue has content
- [ ] Send: /autopilot
- [ ] Wait for scheduled time or send /post
- [ ] Verify auto-post works

## Safety Verification

### Safety Limits
- [ ] Send: /safety
- [ ] Verify limits are active:
  - Max 5 posts/day ✓
  - 2 hour intervals ✓
  - Rate limiting active ✓
- [ ] Try posting 6th time same day
- [ ] Verify bot prevents it

### Instagram Account Check
- [ ] Login to Instagram app
- [ ] Check for any warnings
- [ ] Complete any challenges if prompted
- [ ] Verify posts appear correctly
- [ ] Check captions and hashtags display properly

## Post-Deployment

### Daily Monitoring (First Week)
- [ ] Check Railway logs daily
- [ ] Monitor Instagram for challenges
- [ ] Verify posts going live at scheduled times
- [ ] Check engagement on posts
- [ ] Reply to any comments

### Weekly Tasks
- [ ] Send /stats to review performance
- [ ] Send /queue to check content supply
- [ ] Adjust categories if needed
- [ ] Add trending audio to posts manually
- [ ] Share top posts to story

### Monthly Review
- [ ] Analyze follower growth
- [ ] Review engagement metrics
- [ ] Adjust posting times if needed
- [ ] Update categories based on performance
- [ ] Check Railway usage (free tier = 500 hours)

## Optimization Checklist

### Content Quality
- [ ] Posts have 50k+ likes (viral threshold)
- [ ] Mix of categories (not all same)
- [ ] Captions are unique each time
- [ ] Hashtags relevant to content
- [ ] Queue always has 10+ pending reels

### Engagement Strategy
- [ ] Manually add trending audio after bot posts
- [ ] Reply to all comments within 1 hour
- [ ] Share reels to story
- [ ] Use polls/questions in stories
- [ ] Cross-promote on other platforms

### Technical Optimization
- [ ] Railway deployed on paid tier for 24/7 uptime
- [ ] Logs reviewed weekly for errors
- [ ] Bot updates applied when available
- [ ] Session file backed up
- [ ] Queue regularly refilled

## Troubleshooting Checklist

### Bot Not Responding
- [ ] Check Railway logs for errors
- [ ] Verify environment variables set
- [ ] Restart deployment: `railway up`
- [ ] Check Telegram bot token valid
- [ ] Verify bot not blocked in Telegram

### Posts Not Going Live
- [ ] Check /safety limits
- [ ] Verify queue has content (/queue)
- [ ] Check Instagram account not locked
- [ ] Review Railway logs for errors
- [ ] Test manual post with /post

### Instagram Challenges
- [ ] Open Instagram app
- [ ] Complete verification challenge
- [ ] Wait 24 hours before resuming
- [ ] Reduce posting frequency temporarily
- [ ] Consider using different account

### Download Failures
- [ ] Check hourly rate limit (20/hour)
- [ ] Wait 1 hour and retry
- [ ] Verify Instagram link is valid
- [ ] Check if reel is public
- [ ] Test with different reel

## Emergency Procedures

### Account Locked
```
1. Stop bot: /stop
2. Complete Instagram challenge
3. Wait 24-48 hours
4. Gradually resume with /autopilot
5. Reduce to 3 posts/day for 1 week
```

### Railway Issues
```
1. Check Railway status: status.railway.app
2. Review logs: railway logs
3. Redeploy: railway up
4. Contact Railway support if needed
```

### Data Loss
```
1. All data stored in Railway persistent storage
2. Session file: ig_session.json
3. Queue: content_queue.json
4. History: post_history.json
5. Download Railway backup if needed
```

## Success Metrics

### Week 1 Goals
- [ ] 20-35 posts published
- [ ] No Instagram warnings
- [ ] Bot running 24/7
- [ ] Queue maintained > 10 reels
- [ ] All posts have captions/hashtags

### Month 1 Goals
- [ ] 100+ posts published
- [ ] Consistent engagement
- [ ] 500-2000 new followers
- [ ] Autopilot running smoothly
- [ ] Zero downtime

### Month 3 Goals
- [ ] 300+ posts published
- [ ] 2000-5000 new followers
- [ ] Regular engagement from followers
- [ ] Potential brand collaboration inquiries
- [ ] Optimized posting strategy

## Notes

### Important Reminders
- ⚠️ Always monitor first week closely
- ⚠️ Complete Instagram challenges immediately
- ⚠️ Don't exceed safety limits manually
- ⚠️ Add trending audio for maximum reach
- ⚠️ Engage with your audience actively

### Best Practices
- ✅ Start with test account
- ✅ Gradually increase posting frequency
- ✅ Mix content categories
- ✅ Reply to comments quickly
- ✅ Share posts to story
- ✅ Use trending audio
- ✅ Monitor analytics daily

---

## 🎉 Deployment Complete!

Once all items are checked:
```
✅ Bot is live on Railway
✅ Autopilot enabled
✅ Safety limits active
✅ Content queue filled
✅ Monitoring in place

You're ready to grow! 🚀
```

**Next: Focus on engagement and watch your Instagram grow!**
