# 🚀 QUICK START GUIDE - 5 MINUTES TO DEPLOY

## Step 1: Get Telegram Bot Token (2 minutes)

```
1. Open Telegram app
2. Search: @BotFather
3. Send: /newbot
4. Name your bot: "My IG Growth Bot"
5. Username: my_ig_bot (must end with 'bot')
6. Copy the token (looks like: 1234567890:ABCdefGHIjklMNOpqrsTUVwxyz)
```

## Step 2: Deploy to Railway (3 minutes)

### Option A: One-Click Deploy (Easiest)

```
1. Go to: https://railway.app
2. Sign up (free, use GitHub)
3. Click "New Project"
4. Select "Deploy from GitHub repo"
5. Upload this folder as a GitHub repo
6. Railway auto-detects and deploys!
```

### Option B: CLI Deploy (Faster)

```bash
# Install Railway CLI
npm i -g @railway/cli

# In this folder
railway login
railway init
railway up
```

## Step 3: Set Environment Variables (1 minute)

In Railway dashboard:

```
1. Click your project
2. Go to "Variables" tab
3. Click "Add Variable"
4. Add these 3 variables:

   Variable Name: TELEGRAM_BOT_TOKEN
   Value: (paste your bot token from Step 1)

   Variable Name: INSTAGRAM_USERNAME
   Value: your_ig_username

   Variable Name: INSTAGRAM_PASSWORD
   Value: your_ig_password

5. Click "Deploy" (Railway auto-restarts)
```

## Step 4: Verify It Works (1 minute)

```
1. Open Telegram
2. Search for your bot name
3. Send: /start
4. You should see welcome message! 🎉
```

## Step 5: Enable Autopilot (10 seconds)

```
In Telegram bot:
Send: /autopilot

✅ DONE! Bot will now post automatically! 🚀
```

---

## 🎯 What Happens Next?

```
✅ Bot finds viral content automatically
✅ Posts 4x daily at peak times:
   - 9:00 AM
   - 12:00 PM
   - 5:00 PM
   - 9:00 PM
✅ Generates unique captions each time
✅ Tracks everything
✅ Stays under safety limits
```

---

## ⚙️ Commands You'll Use

```
/autopilot - Turn on auto-posting (do this first!)
/stats - View your statistics
/queue - See what's queued to post
/find - Manually add viral content
/help - Get help
```

---

## 💰 Cost

```
✅ First 500 hours: FREE
✅ After that: $5/month for unlimited

For 24/7 uptime = $5/month (totally worth it!)
```

---

## 🛡️ Is This Safe?

```
✅ Max 5 posts per day (Instagram allows ~10)
✅ 2-hour gaps between posts
✅ Human-like delays
✅ Rate limit protection
✅ Session management

Bot is designed to AVOID bans! 🛡️
```

---

## ❓ Troubleshooting

### Bot not responding?
```bash
# Check Railway logs
railway logs

# Common fix: Redeploy
railway up --detach
```

### Instagram challenge?
```
1. Open Instagram app
2. Complete the security challenge
3. Wait 1 hour
4. Bot will auto-resume
```

### Want to test first?
```
Use a test Instagram account initially
Switch to main account after testing
```

---

## 🎯 Pro Tips

1. **Add Trending Audio**
   - After bot posts, open IG app
   - Edit reel → Add trending music
   - This 10x the reach! 🚀

2. **Engage Fast**
   - Reply to comments in first hour
   - Like responses
   - Share to story

3. **Mix Categories**
   - /find → Try different categories
   - Variety = more reach

4. **Check Stats Daily**
   - /stats to monitor growth
   - Adjust strategy as needed

---

## 🚀 Ready?

```bash
# Deploy now!
railway up

# Then in Telegram:
/autopilot

# That's it! Watch your Instagram grow! 📈
```

---

**Questions? Check README.md for detailed docs!**
