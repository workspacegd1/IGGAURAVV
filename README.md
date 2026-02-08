# 🚀 Instagram Viral Growth Bot

**Fully automated Instagram growth bot with AI-powered captions, auto-posting, and safety limits to avoid bans.**

## ✨ Features

### 🤖 **AUTOPILOT MODE**
- Automatically finds viral content from Instagram
- Posts at optimal times (9 AM, 12 PM, 5 PM, 9 PM)
- Queues content for consistent posting
- Zero manual intervention needed

### 🎯 **Viral Content Engine**
- Auto-generates engaging captions with proven hooks
- 20-30 strategic hashtags per category
- Call-to-actions that drive engagement
- Smart emoji placement

### 🛡️ **Safety & Ban Prevention**
- Max 5 posts per day (Instagram-safe limit)
- 2-hour minimum interval between posts
- Rate limiting on downloads
- Human-like delays (3-7 seconds)
- Session management

### 📊 **Smart Categories**
- Viral
- Funny
- Motivation
- Dance
- Food
- Fashion
- Fitness
- Travel
- Lifestyle

### 📈 **Analytics & Tracking**
- Post history
- Daily statistics
- Queue management
- Safety monitoring

## 🚂 Railway Deployment (5 Minutes)

### **Prerequisites**
- Railway account (free): [railway.app](https://railway.app)
- Telegram Bot Token (get from @BotFather)
- Instagram account

### **Step 1: Get Telegram Bot Token**
```
1. Open Telegram
2. Search for @BotFather
3. Send: /newbot
4. Follow instructions
5. Copy your bot token
```

### **Step 2: Deploy to Railway**

#### **Option A: Using Railway CLI (Recommended)**

```bash
# Install Railway CLI
npm i -g @railway/cli

# Navigate to bot folder
cd ig_viral_bot

# Login to Railway
railway login

# Initialize project
railway init

# Deploy
railway up

# Set environment variables
railway variables set TELEGRAM_BOT_TOKEN=your_telegram_token_here
railway variables set INSTAGRAM_USERNAME=your_ig_username
railway variables set INSTAGRAM_PASSWORD=your_ig_password

# View logs
railway logs
```

#### **Option B: Using Railway Dashboard**

```
1. Go to https://railway.app
2. Click "New Project" → "Deploy from GitHub repo"
3. Connect your GitHub account
4. Select this repository
5. Click "Add variables" and set:
   - TELEGRAM_BOT_TOKEN
   - INSTAGRAM_USERNAME
   - INSTAGRAM_PASSWORD
6. Click "Deploy"
```

### **Step 3: Verify Deployment**

```bash
# Check if bot is running
railway logs --follow

# You should see:
# 🤖 BOT STARTED - Autopilot Ready!
# 📊 Safety limits: 5 posts/day
# ⏰ Auto-post times: ['09:00', '12:00', '17:00', '21:00']
```

### **Step 4: Start Using Bot**

```
1. Open Telegram
2. Search for your bot name
3. Send: /start
4. Enable autopilot: /autopilot
5. Done! Bot runs 24/7
```

## 🎮 Bot Commands

### **Essential Commands**
- `/start` - Welcome & stats
- `/autopilot` - Enable auto-posting mode ⭐
- `/stop` - Disable auto-posting
- `/help` - Complete guide

### **Content Management**
- `/find` - Search for viral content
- `/queue` - View posting queue
- `/post` - Manually post from queue

### **Analytics**
- `/stats` - View all statistics
- `/safety` - Check safety limits

### **Quick Post**
Just send any Instagram reel link and bot will:
1. Download it
2. Generate viral caption
3. Post to your account

## 📖 How It Works

### **Autopilot Mode (Recommended)**

```
1. Enable: /autopilot

2. Bot automatically:
   ✅ Searches for viral content in your niches
   ✅ Downloads high-performing reels (50k+ likes)
   ✅ Generates unique captions with hashtags
   ✅ Posts at optimal times (4x daily)
   ✅ Tracks everything
   ✅ Respects safety limits

3. You do nothing! 🎉
```

### **Manual Mode**

```
1. Find content: /find
2. Select category (Viral, Funny, etc.)
3. Bot finds 10 viral reels
4. Posts from queue: /post
5. Bot posts with viral caption
```

### **Quick Post Mode**

```
1. Find a reel on Instagram
2. Copy link
3. Send to bot
4. Select category
5. Bot posts immediately
```

## 🛡️ Safety Features

### **Instagram Ban Prevention**

The bot includes multiple safety mechanisms:

✅ **Daily Limits**
- Max 5 posts per day (Instagram allows ~10, we stay safe)
- 2-hour minimum gap between posts
- 20 downloads per hour max

✅ **Human-Like Behavior**
- Random delays (3-7 seconds) between actions
- Variable posting times
- Session persistence
- Rate limit detection

✅ **Monitoring**
- Tracks all actions
- Warns before limits
- Auto-stops if detected rate limiting
- Daily reset at midnight

### **Current Safety Settings**
```python
max_posts_per_day: 5
min_post_interval: 2 hours
max_downloads_per_hour: 20
cooldown_after_action: 60 seconds
```

## 📊 Example Usage

### **Day 1: Setup**
```
You: /start
Bot: Welcome! 🚀

You: /autopilot
Bot: ✅ Autopilot enabled!
     🔍 Building content queue...
     ✅ Added 30 viral reels to queue!

Bot: Sit back and relax! 😎
```

### **Day 2-30: Automated Growth**
```
9:00 AM  - Bot posts viral reel
12:00 PM - Bot posts funny reel
5:00 PM  - Bot posts motivation reel
9:00 PM  - Bot posts dance reel

You check stats:
/stats

📊 Total Posts: 120
📈 Avg Engagement: Growing!
🎯 Queue: 25 pending reels
```

## 💡 Pro Tips

### **Maximum Growth Strategy**

1. **Enable Autopilot**
   ```
   /autopilot
   ```
   Set it and forget it!

2. **Diversify Categories**
   ```
   Mix Viral + Funny + Motivation
   More variety = more reach
   ```

3. **Monitor Queue**
   ```
   /queue (check weekly)
   Ensure 10+ reels pending
   ```

4. **Add Trending Audio Manually**
   ```
   After bot posts → Open IG app
   Edit reel → Add trending song
   This MASSIVELY boosts reach!
   ```

5. **Engage Quickly**
   ```
   First hour after posting:
   - Reply to ALL comments
   - Like responses
   - Share to story
   ```

6. **Check Safety**
   ```
   /safety (daily)
   Ensure you're under limits
   ```

## 🔧 Customization

### **Change Posting Times**
Edit `viral_bot.py`:
```python
AUTO_POST_TIMES = ['09:00', '12:00', '17:00', '21:00']
# Change to your preferred times
```

### **Change Categories**
Edit `viral_bot.py`:
```python
auto_poster.config['categories'] = ['viral', 'funny', 'motivation']
# Add/remove categories
```

### **Adjust Safety Limits**
Edit `viral_bot.py`:
```python
SAFETY_LIMITS = {
    'max_posts_per_day': 5,  # Change to 3-7
    'min_post_interval': 7200,  # 2 hours
}
```

## 🐛 Troubleshooting

### **Bot not starting?**
```bash
# Check logs
railway logs

# Common issues:
1. Environment variables not set
2. Instagram login failed (check credentials)
3. Telegram token invalid
```

### **Bot not posting?**
```bash
# Check safety limits
/safety

# Possible reasons:
1. Daily limit reached (5 posts)
2. Too soon since last post (2h minimum)
3. Queue is empty (use /find)
```

### **Instagram challenge required?**
```bash
# Instagram detected unusual activity
1. Open Instagram app
2. Complete the challenge
3. Wait 24 hours
4. Restart bot
```

### **Download failed?**
```bash
# Hourly limit reached
Wait 1 hour and try again

# Or link invalid
Check Instagram URL is correct
```

## 📈 Expected Results

### **Week 1**
- 20-35 posts (bot warming up)
- Learning what works
- Building consistency

### **Week 2-4**
- 35 posts per week
- Engagement increasing
- Follower growth starting

### **Month 2+**
- Consistent growth
- Better engagement rates
- Potential brand deals

**Typical Growth:** 1000-5000 new followers in first month (depends on niche and content quality)

## 💰 Cost

### **Railway Hosting**
- **Free:** 500 hours/month (~20 days)
- **Paid:** $5/month (unlimited, recommended)

### **Why $5 is worth it:**
- Bot posts 140 reels/month for you
- Saves 10+ hours of manual work
- 1 brand deal = $50-500 (10-100x ROI)
- Automated growth while you sleep

## 🔐 Security

### **Best Practices**
✅ Never commit passwords to GitHub
✅ Use environment variables
✅ Enable 2FA on Instagram
✅ Use app-specific password if available
✅ Keep session file secure

### **Session Management**
Bot saves Instagram session in `ig_session.json`:
- Reuses login session (fewer challenges)
- File is auto-created
- Don't share this file
- Added to .gitignore

## 📞 Support

### **Issues?**
1. Check `/help` in bot
2. Review Railway logs
3. Check safety limits
4. Verify environment variables

### **Instagram Banned?**
This bot is designed to avoid bans, but:
- Always follow Instagram's ToS
- Don't exceed safety limits
- Take breaks if needed
- Use personal account (not main business)

## 📄 License

MIT License - Free to use and modify

## ⚠️ Disclaimer

This bot is for educational purposes. Use responsibly and follow Instagram's Terms of Service. The developers are not responsible for any account actions taken by Instagram.

---

## 🚀 Ready to Go Viral?

```bash
# Deploy now
railway up

# Enable autopilot
/autopilot

# Watch your Instagram grow! 📈
```

**Made with ❤️ for Instagram growth**
