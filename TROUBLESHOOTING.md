# 🔧 TROUBLESHOOTING GUIDE

## Common Issues & Solutions

### 1. Bot Not Starting

#### Symptoms
- Bot doesn't respond in Telegram
- No "BOT STARTED" in Railway logs
- Bot shows offline

#### Solutions

**Check Environment Variables:**
```bash
# In Railway dashboard
1. Go to Variables tab
2. Verify all 3 variables exist:
   - TELEGRAM_BOT_TOKEN
   - INSTAGRAM_USERNAME
   - INSTAGRAM_PASSWORD
3. No extra spaces or quotes
4. Redeploy after fixing
```

**Check Logs:**
```bash
railway logs

# Look for errors like:
# "TELEGRAM_BOT_TOKEN not set!" → Add variable
# "Instagram login failed" → Check credentials
# "Invalid token" → Regenerate bot token
```

**Redeploy:**
```bash
railway up --detach
```

---

### 2. Instagram Login Failed

#### Symptoms
- "Instagram login failed" in logs
- "LoginRequired" error
- "ChallengeRequired" error

#### Solutions

**Option 1: Complete Challenge**
```
1. Open Instagram app
2. Login with same credentials
3. Complete any security challenges
4. Wait 1 hour
5. Restart bot: railway restart
```

**Option 2: Use App Password**
```
1. Go to Instagram settings
2. Security → App passwords
3. Generate password
4. Use this in INSTAGRAM_PASSWORD variable
```

**Option 3: Fresh Session**
```bash
# Delete old session
railway run rm ig_session.json

# Redeploy
railway up
```

**Option 4: Disable 2FA Temporarily**
```
1. Instagram app → Settings → Security
2. Turn off Two-Factor Authentication
3. Deploy bot
4. Once working, re-enable 2FA with app password
```

---

### 3. Posts Not Going Live

#### Symptoms
- Queue has content but nothing posts
- "Daily limit reached" message
- Bot silent during post times

#### Solutions

**Check Safety Limits:**
```
Send to bot: /safety

If "5/5 posts today" → Wait until tomorrow
If "Wait X minutes" → Post interval not met
```

**Check Queue:**
```
Send to bot: /queue

If "Queue is empty" → Send: /find
If shows pending → Send: /post to test manual post
```

**Check Autopilot Status:**
```
Send to bot: /stats

If "Autopilot: 🔴 OFF" → Send: /autopilot
```

**Force Manual Post:**
```
Send to bot: /post

This bypasses schedule and posts now
(if safety limits allow)
```

---

### 4. Download Failures

#### Symptoms
- "Download failed" error
- "Download limit reached"
- No video downloaded

#### Solutions

**Rate Limit Hit:**
```
Max 20 downloads per hour

Solution:
- Wait 1 hour
- Or reduce auto-find frequency
```

**Invalid Link:**
```
Ensure link format:
✅ https://instagram.com/reel/ABC123/
✅ https://www.instagram.com/p/XYZ789/
❌ instagram.com/reel/... (missing https://)
```

**Private Account:**
```
Bot can't download from private accounts

Solution:
- Only use public reels
- Or follow account with bot's IG account
```

**Deleted Reel:**
```
Original reel may have been deleted

Solution:
- Try different reel
- Clear queue: /queue and manually pick new content
```

---

### 5. Railway Deployment Issues

#### Symptoms
- "Build failed"
- "Deployment error"
- Bot crashes after deployment

#### Solutions

**Check Build Logs:**
```bash
railway logs --build

# Common errors:
# "requirements.txt not found" → Ensure file exists
# "Module not found" → Check requirements.txt
# "Python version error" → Verify runtime.txt
```

**Verify File Structure:**
```
ig_viral_bot/
├── viral_bot.py ✓
├── requirements.txt ✓
├── Procfile ✓
├── runtime.txt ✓
├── README.md
└── .gitignore
```

**Check Procfile:**
```
Should contain exactly:
worker: python viral_bot.py
```

**Redeploy from Scratch:**
```bash
railway unlink
railway init
railway up
```

---

### 6. Caption Generation Issues

#### Symptoms
- Captions too long
- Hashtags not showing
- Emoji errors

#### Solutions

**Caption Too Long:**
```
Instagram limit: 2200 characters

Bot automatically truncates, but if error:
- Edit viral_bot.py
- Reduce hashtag count
- Shorten hooks
```

**Missing Hashtags:**
```
Check Instagram app:
- Hashtags may be hidden if >30
- Or if Instagram flagged as spam

Solution:
- Reduce to 20-25 hashtags
- Mix popular + niche tags
```

**Emoji Errors:**
```
Rare Unicode issues

Solution:
- Check viral_bot.py encoding is UTF-8
- Remove problematic emojis from emoji_combos list
```

---

### 7. Queue Management Issues

#### Symptoms
- Queue empty constantly
- Can't add to queue
- Duplicate content

#### Solutions

**Queue Empty:**
```
Send: /find
Select category
Wait for search to complete

Or enable autopilot:
Send: /autopilot
Bot auto-refills queue
```

**Can't Add Content:**
```
Check if content already in queue:
Send: /queue

If duplicate, bot skips automatically
Try different hashtag/category
```

**Auto-Refill Not Working:**
```
Check autopilot config in bot:
- min_queue_size should be 3
- categories list not empty
- enabled = true

If issues, redeploy
```

---

### 8. Safety Limit Errors

#### Symptoms
- "Daily limit reached" before 5 posts
- Can't post even after waiting
- Safety data corrupted

#### Solutions

**Reset Safety Data:**
```bash
# In Railway CLI
railway run rm safety_data.json
railway restart

# This resets counters
```

**Time Zone Issues:**
```
Check Railway time zone:
railway variables set TZ=Asia/Kolkata

(Replace with your timezone)
```

**Manual Override (Emergency Only):**
```python
# Edit viral_bot.py
SAFETY_LIMITS = {
    'max_posts_per_day': 3,  # Reduce if needed
    'min_post_interval': 10800,  # 3 hours
}

# Redeploy
```

---

### 9. Instagram Challenge Required

#### Symptoms
- "ChallengeRequired" in logs
- Instagram asks to verify it's you
- Posts stop going through

#### Solutions

**Complete Challenge:**
```
1. Open Instagram app
2. You'll see a notification
3. Verify your identity:
   - Phone number
   - Email code
   - Photo verification
4. Wait 24 hours
5. Restart bot
```

**Prevent Challenges:**
```
✅ Use same IP as Instagram app
✅ Don't exceed safety limits
✅ Add delays between actions
✅ Use app password
✅ Login from app first
```

**If Challenge Won't Clear:**
```
1. Stop bot: /stop
2. Wait 48 hours
3. Login to IG from same device
4. Use account normally for 2-3 days
5. Restart bot gradually (1-2 posts/day)
```

---

### 10. Performance Issues

#### Symptoms
- Bot slow to respond
- Deployment crashes
- Out of memory errors

#### Solutions

**Railway Memory Limit:**
```
Free tier: 512MB RAM

If exceeded:
1. Upgrade to Hobby plan ($5/mo)
2. Or optimize bot:
   - Reduce queue size
   - Clear old downloads
   - Limit concurrent operations
```

**Clear Downloads Folder:**
```bash
# Downloads folder can grow large
railway run rm -rf downloads/*

# Bot auto-creates as needed
```

**Optimize Performance:**
```python
# Edit viral_bot.py
# Reduce these if needed:
max_results=5  # Instead of 10
amount=30  # Instead of 50
```

---

## Error Code Reference

### Instagram API Errors

```
LoginRequired
→ Session expired, need fresh login
→ Solution: Delete ig_session.json, redeploy

PleaseWaitFewMinutes
→ Rate limited by Instagram
→ Solution: Wait 15 minutes, automatic retry

ChallengeRequired
→ Instagram needs verification
→ Solution: Complete challenge in app

PrivateError
→ Account is private
→ Solution: Make public or follow with bot account

MediaNotFound
→ Reel deleted or unavailable
→ Solution: Try different reel
```

### Telegram Errors

```
Unauthorized
→ Invalid bot token
→ Solution: Regenerate token from @BotFather

NetworkError
→ Railway network issue
→ Solution: Wait and retry, check Railway status

TimedOut
→ Request too slow
→ Solution: Normal, bot auto-retries
```

### Railway Errors

```
Build Failed
→ Code or config issue
→ Solution: Check logs, verify file structure

Out of Memory
→ Exceeded 512MB limit
→ Solution: Upgrade plan or optimize code

Service Unavailable
→ Railway platform issue
→ Solution: Check status.railway.app
```

---

## Prevention Checklist

### Avoid Instagram Bans
- [ ] Never exceed 5 posts/day
- [ ] Wait 2 hours between posts minimum
- [ ] Use high-quality, relevant content
- [ ] Don't use banned hashtags
- [ ] Engage with your audience
- [ ] Complete challenges immediately
- [ ] Use same device/IP when possible

### Avoid Bot Crashes
- [ ] Set all environment variables
- [ ] Monitor Railway logs weekly
- [ ] Keep queue filled (10+ reels)
- [ ] Clear downloads folder monthly
- [ ] Update dependencies quarterly
- [ ] Test after any code changes

### Optimal Performance
- [ ] Use Railway Hobby plan for 24/7
- [ ] Enable autopilot for consistency
- [ ] Monitor queue size daily
- [ ] Check safety limits before manual posts
- [ ] Backup session file weekly
- [ ] Review analytics monthly

---

## Getting Help

### Self-Service
1. Check this guide first
2. Review Railway logs: `railway logs`
3. Test with /stats and /safety commands
4. Search README.md

### Railway Support
- Dashboard: railway.app
- Docs: docs.railway.app
- Status: status.railway.app
- Discord: discord.gg/railway

### Instagram Support
- Help Center: help.instagram.com
- If locked out: instagram.com/accounts/login/
- Report problem: In Instagram app → Settings → Help

---

## Emergency Commands

### Stop Everything
```
In Telegram bot:
/stop

In Railway:
railway down
```

### Fresh Start
```bash
# Delete all data
railway run rm *.json

# Redeploy
railway up

# Reconfigure
railway variables set TELEGRAM_BOT_TOKEN=...
railway variables set INSTAGRAM_USERNAME=...
railway variables set INSTAGRAM_PASSWORD=...
```

### Backup Data
```bash
# Download important files
railway run cat post_history.json > backup_posts.json
railway run cat content_queue.json > backup_queue.json
railway run cat ig_session.json > backup_session.json
```

---

## Still Having Issues?

### Debug Mode
```bash
# Enable verbose logging
railway variables set DEBUG=true
railway logs --follow

# Check every action in detail
```

### Test Locally First
```bash
# Run on your computer
pip install -r requirements.txt

# Set variables
export TELEGRAM_BOT_TOKEN=your_token
export INSTAGRAM_USERNAME=your_username
export INSTAGRAM_PASSWORD=your_password

# Run bot
python viral_bot.py

# Debug locally then deploy
```

---

**Most issues are solved by:**
1. Checking environment variables ✅
2. Reviewing Railway logs ✅
3. Completing Instagram challenges ✅
4. Respecting safety limits ✅

**When in doubt: Redeploy! 🚀**
