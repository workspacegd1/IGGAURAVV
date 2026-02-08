import os
import logging
import random
import time
import json
from datetime import datetime, timedelta
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from instaloader import Instaloader, Post
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, PleaseWaitFewMinutes, ChallengeRequired
import re
import schedule
import threading

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Configuration from environment variables
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
INSTAGRAM_USERNAME = os.getenv('INSTAGRAM_USERNAME')
INSTAGRAM_PASSWORD = os.getenv('INSTAGRAM_PASSWORD')

# Safety limits to avoid Instagram ban
SAFETY_LIMITS = {
    'max_posts_per_day': 5,  # Instagram allows ~10, we stay safe at 5
    'min_post_interval': 7200,  # 2 hours between posts (in seconds)
    'max_likes_per_hour': 30,  # For auto-engagement
    'max_follows_per_hour': 20,
    'max_downloads_per_hour': 20,
    'cooldown_after_action': 60,  # 1 minute cooldown after each action
}

# Auto-posting schedule (peak engagement times)
AUTO_POST_TIMES = ['09:00', '12:00', '17:00', '21:00']

# Instagram client
ig_client = Client()
ig_client.delay_range = [3, 7]  # Random delay between actions (3-7 seconds)

# Login to Instagram
try:
    session_file = 'ig_session.json'
    if os.path.exists(session_file):
        ig_client.load_settings(session_file)
        ig_client.login(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
        logger.info("Logged in using saved session")
    else:
        ig_client.login(INSTAGRAM_USERNAME, INSTAGRAM_PASSWORD)
        ig_client.dump_settings(session_file)
        logger.info("New login successful")
except Exception as e:
    logger.error(f"Instagram login failed: {e}")

# ========== SAFETY MANAGER ==========
class SafetyManager:
    def __init__(self):
        self.data_file = 'safety_data.json'
        self.load_data()
    
    def load_data(self):
        """Load safety tracking data"""
        try:
            with open(self.data_file, 'r') as f:
                self.data = json.load(f)
        except:
            self.data = {
                'posts_today': [],
                'last_post_time': None,
                'downloads_this_hour': [],
                'likes_this_hour': [],
                'follows_this_hour': [],
                'daily_reset_date': datetime.now().strftime('%Y-%m-%d')
            }
    
    def save_data(self):
        """Save safety tracking data"""
        with open(self.data_file, 'w') as f:
            json.dump(self.data, f, indent=2)
    
    def reset_if_new_day(self):
        """Reset daily counters"""
        today = datetime.now().strftime('%Y-%m-%d')
        if self.data['daily_reset_date'] != today:
            self.data['posts_today'] = []
            self.data['daily_reset_date'] = today
            self.save_data()
            logger.info("Daily safety counters reset")
    
    def can_post(self):
        """Check if we can post now"""
        self.reset_if_new_day()
        
        # Check daily limit
        if len(self.data['posts_today']) >= SAFETY_LIMITS['max_posts_per_day']:
            return False, f"Daily limit reached ({SAFETY_LIMITS['max_posts_per_day']} posts)"
        
        # Check time interval
        if self.data['last_post_time']:
            last_post = datetime.fromisoformat(self.data['last_post_time'])
            time_since = (datetime.now() - last_post).total_seconds()
            if time_since < SAFETY_LIMITS['min_post_interval']:
                wait_time = int((SAFETY_LIMITS['min_post_interval'] - time_since) / 60)
                return False, f"Wait {wait_time} minutes between posts"
        
        return True, "OK"
    
    def record_post(self):
        """Record a post"""
        self.data['posts_today'].append(datetime.now().isoformat())
        self.data['last_post_time'] = datetime.now().isoformat()
        self.save_data()
    
    def can_download(self):
        """Check if we can download"""
        # Clean old entries (older than 1 hour)
        cutoff = datetime.now() - timedelta(hours=1)
        self.data['downloads_this_hour'] = [
            d for d in self.data['downloads_this_hour']
            if datetime.fromisoformat(d) > cutoff
        ]
        
        if len(self.data['downloads_this_hour']) >= SAFETY_LIMITS['max_downloads_per_hour']:
            return False
        
        return True
    
    def record_download(self):
        """Record a download"""
        self.data['downloads_this_hour'].append(datetime.now().isoformat())
        self.save_data()
    
    def get_stats(self):
        """Get safety stats"""
        self.reset_if_new_day()
        return {
            'posts_today': len(self.data['posts_today']),
            'posts_remaining': SAFETY_LIMITS['max_posts_per_day'] - len(self.data['posts_today']),
            'last_post': self.data['last_post_time']
        }

safety_manager = SafetyManager()

# ========== VIRAL CAPTION GENERATOR ==========
class ViralCaptionEngine:
    def __init__(self):
        self.hooks = [
            "POV:",
            "Nobody:",
            "Wait for it...",
            "This is crazy...",
            "You won't believe this",
            "Tag someone who",
            "If you know, you know",
            "This hits different",
            "Tell me why",
            "The way I",
            "When you realize",
            "Plot twist:",
            "Real talk:",
            "Fun fact:",
            "Quick reminder:",
        ]
        
        self.ctas = [
            "\n\n💬 Drop a 🔥 if you agree!",
            "\n\n❤️ Double tap if you relate!",
            "\n\n📲 Send this to someone who needs it!",
            "\n\n🔔 Follow @{username} for more!",
            "\n\n💯 Tag a friend below!",
            "\n\n⬇️ Comment your thoughts!",
            "\n\n✨ Save this for later!",
            "\n\n👇 Share your experience!",
            "\n\n🎯 Who can relate?",
            "\n\n💭 What do you think?",
        ]
        
        self.hashtags = {
            'viral': [
                "#viral #viralvideos #trending #fyp #foryou #foryoupage #explore #explorepage #reels #reelsinstagram #instagram #instagood #instaviral #trendingnow #viralreels #instadaily #reelitfeelit #reelsvideo #viralpost #trendingreels",
                "#viral #trending #explore #explorepage #foryou #fyp #reels #instagram #instagood #reelsinstagram #viralreels #trend #trendingreels #instareels #reelsvideo #viralvideos #instaviral #exploremore #viral🔥 #reelkarofeelkaro",
            ],
            'funny': [
                "#funny #comedy #memes #lol #funnyvideos #humor #fun #funnymemes #comedyreels #funnyreels #laugh #jokes #hilarious #entertainment #funnyaf #comedyvideos #memesdaily #lmao #funnymeme #viral",
                "#comedy #funny #meme #funnyvideos #lol #humor #jokes #laugh #funnyreels #comedyvideo #funnymemes #hilarious #fun #entertainment #funnyaf #comedyreels #laughing #funnyclips #humor #funnyvideo",
            ],
            'motivation': [
                "#motivation #motivational #motivationalquotes #quotes #inspiration #inspirational #success #mindset #positivity #goals #hustle #grind #entrepreneur #inspired #successquotes #mindsetiseverything #motivationmonday #motivationalquote #successmindset #inspire",
                "#motivation #inspiration #success #goals #mindset #entrepreneur #hustle #motivated #inspirationalquotes #successquotes #positivevibes #grind #entrepreneurship #motivationalquotes #mindsetmatters #goaldigger #hustlehard #successmindset #bossmindset #quotestoliveby",
            ],
            'lifestyle': [
                "#lifestyle #lifestyleblogger #life #daily #dailyvlog #vlog #aesthetic #aestheticvideos #relatable #relatablecontent #mood #vibe #vibes #lifestylevlogger #dailylife #aestheticreels #moodboard #vibecheck #relatablereels #aestheticfeed",
                "#lifestyle #life #vlog #aesthetic #relatable #mood #vibes #daily #lifestyleblogger #aestheticvideos #relatablecontent #dailyvlog #aestheticreels #vibecheck #moodboard #lifestylevlog #aestheticfeed #dailylife #relatablereels #aestheticvibes",
            ],
            'dance': [
                "#dance #dancer #dancing #dancevideo #dancereels #choreography #dancers #dancelife #dancersofinstagram #dancelover #moves #groove #dancechallenge #dancecover #dancemoves #instadance #dancerslife #dancevideos #dancersofinsta #dancemusic",
                "#dance #dancing #dancer #choreography #dancevideo #dancereels #dancelife #dancechallenge #dancecover #dancemoves #dancers #dancersofinstagram #dancelover #instadance #dancerlife #dancemusic #groove #moves #dancersofinsta #dancevideos",
            ],
            'food': [
                "#food #foodie #foodporn #foodlover #foodphotography #foodstagram #instafood #foodblogger #yummy #delicious #foodgasm #tasty #foodreels #foodvideo #foodiesofinstagram #recipe #cooking #homemade #foodlove #foodheaven",
                "#food #foodie #yummy #delicious #foodporn #instafood #foodlover #tasty #foodstagram #foodphotography #foodblogger #foodgasm #foodreels #recipe #cooking #foodvideo #homemade #foodiesofinstagram #foodheaven #foodlove",
            ],
            'fashion': [
                "#fashion #fashionblogger #style #ootd #outfitoftheday #fashionista #fashionstyle #outfitinspo #styleinspo #fashionreels #fashiongram #fashionable #outfit #outfitinspiration #fashionaddict #fashionlover #instafashion #stylish #fashionpost #fashionphotography",
                "#fashion #style #ootd #fashionblogger #outfitoftheday #fashionista #outfit #fashionstyle #outfitinspo #styleinspo #fashionreels #instafashion #fashionable #fashiongram #outfitinspiration #fashionaddict #stylish #fashionpost #fashionlover #fashionphotography",
            ],
            'fitness': [
                "#fitness #gym #workout #fit #fitnessmotivation #gymlife #gymmotivation #fitfam #exercise #training #muscle #bodybuilding #fitnessreels #fitnessjourney #fitlife #workoutmotivation #gymreels #fitnessgoals #getfit #gymtime",
                "#fitness #gym #workout #fit #fitnessmotivation #training #exercise #gymlife #fitfam #gymmotivation #fitnessreels #bodybuilding #muscle #fitnessjourney #workoutmotivation #fitlife #gymreels #fitnessgoals #gymtime #getfit",
            ],
            'travel': [
                "#travel #travelphotography #traveling #travelgram #instatravel #travelblogger #explore #wanderlust #adventure #trip #vacation #travelreels #travelvideo #traveltheworld #traveladdict #traveller #explorer #exploremore #traveldiaries #travelling",
                "#travel #travelphotography #travelgram #instatravel #wanderlust #traveling #travelblogger #adventure #explore #trip #vacation #travelreels #traveltheworld #explorer #travelvideo #traveladdict #exploremore #traveller #traveldiaries #travelling",
            ],
        }
        
        self.emoji_combos = ["🔥", "💯", "✨", "❤️", "👀", "😂", "🎯", "💪", "🚀", "⚡", "🌟", "💎", "🎬", "🎨"]
    
    def generate(self, category='viral', custom_text="", username=""):
        """Generate viral caption"""
        hook = random.choice(self.hooks)
        
        if custom_text:
            caption = f"{hook} {custom_text}"
        else:
            caption = hook
        
        caption += " " + " ".join(random.sample(self.emoji_combos, 3))
        
        cta = random.choice(self.ctas)
        if username:
            cta = cta.replace("{username}", username)
        caption += cta
        
        hashtags = random.choice(self.hashtags.get(category, self.hashtags['viral']))
        caption += f"\n\n{hashtags}"
        
        return caption

caption_engine = ViralCaptionEngine()

# ========== AUTO CONTENT FINDER ==========
class AutoContentFinder:
    def __init__(self, ig_client):
        self.ig_client = ig_client
        self.queue_file = 'content_queue.json'
        self.load_queue()
    
    def load_queue(self):
        """Load content queue"""
        try:
            with open(self.queue_file, 'r') as f:
                self.queue = json.load(f)
        except:
            self.queue = []
    
    def save_queue(self):
        """Save content queue"""
        with open(self.queue_file, 'w') as f:
            json.dump(self.queue, f, indent=2)
    
    def find_viral_content(self, hashtag='viral', min_likes=50000, max_results=10):
        """Find viral reels automatically"""
        try:
            logger.info(f"Searching for viral content: #{hashtag}")
            medias = self.ig_client.hashtag_medias_recent(hashtag, amount=50)
            
            viral_reels = []
            for media in medias:
                if (media.like_count >= min_likes and 
                    media.media_type == 2 and  # Video
                    len(viral_reels) < max_results):
                    
                    viral_reels.append({
                        'shortcode': media.code,
                        'url': f"https://instagram.com/reel/{media.code}",
                        'likes': media.like_count,
                        'views': media.view_count if hasattr(media, 'view_count') else 0,
                        'caption': media.caption_text[:100] if media.caption_text else "",
                        'found_at': datetime.now().isoformat()
                    })
                    
                time.sleep(random.randint(2, 4))  # Random delay
            
            logger.info(f"Found {len(viral_reels)} viral reels")
            return viral_reels
            
        except Exception as e:
            logger.error(f"Error finding viral content: {e}")
            return []
    
    def add_to_queue(self, reel_data, category='viral'):
        """Add reel to posting queue"""
        self.queue.append({
            **reel_data,
            'category': category,
            'status': 'pending',
            'added_at': datetime.now().isoformat()
        })
        self.save_queue()
    
    def get_next_pending(self):
        """Get next pending reel to post"""
        for reel in self.queue:
            if reel['status'] == 'pending':
                return reel
        return None
    
    def mark_posted(self, shortcode):
        """Mark reel as posted"""
        for reel in self.queue:
            if reel['shortcode'] == shortcode:
                reel['status'] = 'posted'
                reel['posted_at'] = datetime.now().isoformat()
        self.save_queue()
    
    def mark_failed(self, shortcode, reason):
        """Mark reel as failed"""
        for reel in self.queue:
            if reel['shortcode'] == shortcode:
                reel['status'] = 'failed'
                reel['failed_reason'] = reason
        self.save_queue()
    
    def get_queue_stats(self):
        """Get queue statistics"""
        pending = sum(1 for r in self.queue if r['status'] == 'pending')
        posted = sum(1 for r in self.queue if r['status'] == 'posted')
        failed = sum(1 for r in self.queue if r['status'] == 'failed')
        
        return {
            'total': len(self.queue),
            'pending': pending,
            'posted': posted,
            'failed': failed
        }

auto_finder = AutoContentFinder(ig_client)

# ========== ENGAGEMENT TRACKER ==========
class EngagementTracker:
    def __init__(self):
        self.posts_file = 'post_history.json'
        self.load_history()
    
    def load_history(self):
        """Load posting history"""
        try:
            with open(self.posts_file, 'r') as f:
                self.history = json.load(f)
        except:
            self.history = []
    
    def save_post(self, media_id, category, caption, shortcode):
        """Save posted content"""
        self.history.append({
            'media_id': media_id,
            'shortcode': shortcode,
            'category': category,
            'caption': caption[:100],
            'posted_at': datetime.now().isoformat(),
        })
        
        with open(self.posts_file, 'w') as f:
            json.dump(self.history, f, indent=2)
    
    def get_post_count(self):
        """Get total posts"""
        return len(self.history)
    
    def get_today_count(self):
        """Get posts today"""
        today = datetime.now().strftime('%Y-%m-%d')
        return sum(1 for p in self.history if p['posted_at'].startswith(today))

engagement_tracker = EngagementTracker()

# ========== INSTAGRAM FUNCTIONS ==========
def extract_ig_shortcode(url):
    """Extract Instagram shortcode from URL"""
    patterns = [
        r'instagram\.com/(?:p|reel|tv)/([^/?]+)',
        r'instagram\.com/reels?/([^/?]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def download_ig_video(shortcode):
    """Download Instagram video with safety checks"""
    if not safety_manager.can_download():
        return None, "", "Download limit reached this hour"
    
    try:
        loader = Instaloader(
            download_videos=True,
            download_video_thumbnails=False,
            download_comments=False,
            save_metadata=False,
            compress_json=False
        )
        
        post = Post.from_shortcode(loader.context, shortcode)
        loader.download_post(post, target=f"downloads/{shortcode}")
        
        safety_manager.record_download()
        time.sleep(SAFETY_LIMITS['cooldown_after_action'])
        
        video_path = None
        for file in os.listdir(f"downloads/{shortcode}"):
            if file.endswith('.mp4'):
                video_path = f"downloads/{shortcode}/{file}"
                break
        
        return video_path, post.caption if post.caption else "", None
    except Exception as e:
        logger.error(f"Download error: {e}")
        return None, "", str(e)

def post_to_instagram(video_path, caption):
    """Post video to Instagram with safety checks"""
    can_post, message = safety_manager.can_post()
    if not can_post:
        return False, message
    
    try:
        media = ig_client.clip_upload(video_path, caption=caption)
        
        if media:
            safety_manager.record_post()
            time.sleep(SAFETY_LIMITS['cooldown_after_action'])
            return True, media.pk
        else:
            return False, "Upload failed"
            
    except PleaseWaitFewMinutes:
        return False, "Instagram rate limit - please wait"
    except ChallengeRequired:
        return False, "Instagram challenge required - check your app"
    except Exception as e:
        logger.error(f"Upload error: {e}")
        return False, str(e)

# ========== AUTO POSTER ==========
class AutoPoster:
    def __init__(self):
        self.enabled = False
        self.config_file = 'autoposter_config.json'
        self.load_config()
    
    def load_config(self):
        """Load auto-poster configuration"""
        try:
            with open(self.config_file, 'r') as f:
                self.config = json.load(f)
        except:
            self.config = {
                'enabled': False,
                'post_times': AUTO_POST_TIMES,
                'categories': ['viral', 'funny', 'motivation'],
                'min_queue_size': 3
            }
    
    def save_config(self):
        """Save configuration"""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def should_post_now(self):
        """Check if it's time to auto-post"""
        if not self.config['enabled']:
            return False
        
        current_time = datetime.now().strftime('%H:%M')
        return current_time in self.config['post_times']
    
    def auto_post(self):
        """Automatically post from queue"""
        try:
            # Check queue size
            stats = auto_finder.get_queue_stats()
            if stats['pending'] < self.config['min_queue_size']:
                logger.info("Queue too small, finding more content...")
                self.refill_queue()
            
            # Get next reel
            reel = auto_finder.get_next_pending()
            if not reel:
                logger.info("No pending reels in queue")
                return False
            
            # Download
            video_path, _, error = download_ig_video(reel['shortcode'])
            if error or not video_path:
                auto_finder.mark_failed(reel['shortcode'], error or "Download failed")
                return False
            
            # Generate caption
            caption = caption_engine.generate(reel.get('category', 'viral'))
            
            # Post
            success, result = post_to_instagram(video_path, caption)
            
            if success:
                auto_finder.mark_posted(reel['shortcode'])
                engagement_tracker.save_post(result, reel['category'], caption, reel['shortcode'])
                logger.info(f"Auto-posted: {reel['shortcode']}")
                
                # Cleanup
                import shutil
                shutil.rmtree(f"downloads/{reel['shortcode']}", ignore_errors=True)
                return True
            else:
                auto_finder.mark_failed(reel['shortcode'], result)
                return False
                
        except Exception as e:
            logger.error(f"Auto-post error: {e}")
            return False
    
    def refill_queue(self):
        """Refill content queue"""
        for category in self.config['categories']:
            hashtag = category if category != 'viral' else 'trending'
            reels = auto_finder.find_viral_content(hashtag, min_likes=30000, max_results=5)
            
            for reel in reels:
                auto_finder.add_to_queue(reel, category)
            
            time.sleep(10)  # Delay between searches

auto_poster = AutoPoster()

# ========== SCHEDULER ==========
def schedule_checker():
    """Background thread to check schedule"""
    while True:
        try:
            if auto_poster.should_post_now():
                logger.info("Scheduled post time reached")
                auto_poster.auto_post()
                time.sleep(3600)  # Sleep 1 hour after posting
            
            time.sleep(60)  # Check every minute
        except Exception as e:
            logger.error(f"Scheduler error: {e}")
            time.sleep(60)

# Start scheduler in background
scheduler_thread = threading.Thread(target=schedule_checker, daemon=True)
scheduler_thread.start()

# ========== BOT COMMANDS ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Welcome message"""
    stats = safety_manager.get_stats()
    queue_stats = auto_finder.get_queue_stats()
    
    welcome = f"""🚀 *VIRAL GROWTH BOT v2.0*

📊 *Today's Stats:*
• Posts: {stats['posts_today']}/{SAFETY_LIMITS['max_posts_per_day']}
• Remaining: {stats['posts_remaining']}
• Queue: {queue_stats['pending']} pending

⚡ *Features:*
• Auto-find viral reels
• Auto-post at best times
• Smart captions & hashtags
• Safety limits (no ban!)

*Commands:*
/autopilot - Enable auto-posting
/find - Find viral content
/queue - View posting queue
/post - Manual post
/stats - View statistics
/safety - Safety settings
/help - Full guide

Let's grow! 🔥"""
    
    await update.message.reply_text(welcome, parse_mode='Markdown')

async def enable_autopilot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Enable auto-posting mode"""
    auto_poster.config['enabled'] = True
    auto_poster.save_config()
    
    # Ensure queue has content
    if auto_finder.get_queue_stats()['pending'] < 3:
        await update.message.reply_text("🔍 Building content queue...")
        auto_poster.refill_queue()
    
    message = f"""✅ *AUTOPILOT ENABLED!*

🤖 Bot will auto-post at:
{', '.join(AUTO_POST_TIMES)}

📋 Queue: {auto_finder.get_queue_stats()['pending']} reels ready

⚙️ Categories: {', '.join(auto_poster.config['categories'])}

🛡️ Safety: Max {SAFETY_LIMITS['max_posts_per_day']} posts/day

Sit back and relax! 😎"""
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def disable_autopilot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Disable auto-posting"""
    auto_poster.config['enabled'] = False
    auto_poster.save_config()
    
    await update.message.reply_text("⏸️ Autopilot disabled. Use /autopilot to re-enable.")

async def find_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Find viral content and add to queue"""
    keyboard = [
        ['Viral 🔥', 'Funny 😂', 'Motivation 💪'],
        ['Dance 💃', 'Food 🍔', 'Fashion 👗'],
        ['Fitness 🏋️', 'Travel ✈️', 'Lifestyle ✨']
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
    
    await update.message.reply_text(
        "🔍 Select category to find viral content:",
        reply_markup=reply_markup
    )
    context.user_data['awaiting_find_category'] = True

async def view_queue(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """View posting queue"""
    stats = auto_finder.get_queue_stats()
    
    message = f"""📋 *CONTENT QUEUE*

Total: {stats['total']}
✅ Pending: {stats['pending']}
📤 Posted: {stats['posted']}
❌ Failed: {stats['failed']}

"""
    
    # Show next 5 pending
    pending_reels = [r for r in auto_finder.queue if r['status'] == 'pending'][:5]
    
    if pending_reels:
        message += "*Next to post:*\n\n"
        for i, reel in enumerate(pending_reels, 1):
            message += f"{i}. ❤️ {reel['likes']:,} | {reel['category']}\n"
    else:
        message += "Queue is empty! Use /find to add content."
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show comprehensive statistics"""
    safety = safety_manager.get_stats()
    queue = auto_finder.get_queue_stats()
    total_posts = engagement_tracker.get_post_count()
    
    stats_message = f"""📊 *YOUR STATISTICS*

*All Time:*
• Total Posts: {total_posts}

*Today:*
• Posted: {safety['posts_today']}
• Remaining: {safety['posts_remaining']}

*Queue:*
• Pending: {queue['pending']}
• Posted: {queue['posted']}
• Failed: {queue['failed']}

*Safety:*
• Max posts/day: {SAFETY_LIMITS['max_posts_per_day']}
• Min interval: {SAFETY_LIMITS['min_post_interval']//3600}h
• Status: {'🟢 Safe' if safety['posts_today'] < 4 else '🟡 Near limit'}

*Autopilot:*
• Status: {'🟢 ON' if auto_poster.config['enabled'] else '🔴 OFF'}
• Next post: {AUTO_POST_TIMES[0] if not safety['last_post'] else 'Waiting...'}

Keep crushing it! 🚀"""
    
    await update.message.reply_text(stats_message, parse_mode='Markdown')

async def safety_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show safety information"""
    info = f"""🛡️ *SAFETY SETTINGS*

To avoid Instagram bans:

*Posting Limits:*
• Max: {SAFETY_LIMITS['max_posts_per_day']} posts per day
• Minimum: {SAFETY_LIMITS['min_post_interval']//3600} hours between posts
• Cooldown: {SAFETY_LIMITS['cooldown_after_action']}s after each action

*Download Limits:*
• Max: {SAFETY_LIMITS['max_downloads_per_hour']} per hour

*Why these limits?*
Instagram monitors unusual activity. Our bot stays under their radar by:
✅ Natural posting intervals
✅ Human-like delays
✅ Realistic daily volumes
✅ Random timing variations

*Current Status:*
{safety_manager.get_stats()['posts_today']}/{SAFETY_LIMITS['max_posts_per_day']} posts today
Status: 🟢 Safe

You're protected! 🛡️"""
    
    await update.message.reply_text(info, parse_mode='Markdown')

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show help guide"""
    help_text = """📖 *COMPLETE GUIDE*

*🤖 AUTOPILOT MODE:*
/autopilot - Enable auto-posting
Bot finds viral content and posts automatically at peak times!

*🔍 MANUAL MODE:*
1. /find - Search viral content
2. Select category
3. Bot adds to queue
4. /post - Post from queue

*📋 QUEUE MANAGEMENT:*
/queue - View pending content
/clear - Clear queue (coming soon)

*📊 ANALYTICS:*
/stats - View all statistics
/safety - Check safety limits

*⚡ QUICK POST:*
Just send any Instagram reel link and bot will:
• Download it
• Generate viral caption
• Post to your account

*🎯 TIPS:*
• Keep autopilot ON for consistent growth
• Post 3-5 reels daily
• Mix different categories
• Respond to comments quickly
• Share reels to story

Need help? Just ask! 💬"""
    
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def manual_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manually trigger post from queue"""
    can_post, message = safety_manager.can_post()
    if not can_post:
        await update.message.reply_text(f"⚠️ {message}")
        return
    
    reel = auto_finder.get_next_pending()
    if not reel:
        await update.message.reply_text("❌ Queue is empty! Use /find first.")
        return
    
    await update.message.reply_text("📥 Downloading and posting...")
    
    # Download
    video_path, _, error = download_ig_video(reel['shortcode'])
    if error or not video_path:
        await update.message.reply_text(f"❌ Download failed: {error}")
        auto_finder.mark_failed(reel['shortcode'], error or "Download failed")
        return
    
    # Generate caption
    caption = caption_engine.generate(reel.get('category', 'viral'), username=INSTAGRAM_USERNAME)
    
    # Post
    success, result = post_to_instagram(video_path, caption)
    
    if success:
        auto_finder.mark_posted(reel['shortcode'])
        engagement_tracker.save_post(result, reel['category'], caption, reel['shortcode'])
        
        stats = safety_manager.get_stats()
        await update.message.reply_text(
            f"✅ Posted successfully!\n\n"
            f"📊 Today: {stats['posts_today']}/{SAFETY_LIMITS['max_posts_per_day']}\n"
            f"⏰ Next post available in {SAFETY_LIMITS['min_post_interval']//3600} hours"
        )
        
        # Cleanup
        import shutil
        shutil.rmtree(f"downloads/{reel['shortcode']}", ignore_errors=True)
    else:
        await update.message.reply_text(f"❌ Post failed: {result}")
        auto_finder.mark_failed(reel['shortcode'], result)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle all messages"""
    message_text = update.message.text
    
    # Handle find category selection
    if context.user_data.get('awaiting_find_category'):
        context.user_data['awaiting_find_category'] = False
        
        category = message_text.lower().split()[0]
        await update.message.reply_text(f"🔍 Searching for viral {category} content...")
        
        hashtag = category if category != 'viral' else 'trending'
        reels = auto_finder.find_viral_content(hashtag, min_likes=30000, max_results=10)
        
        if reels:
            for reel in reels:
                auto_finder.add_to_queue(reel, category)
            
            await update.message.reply_text(
                f"✅ Added {len(reels)} viral reels to queue!\n\n"
                f"Use /queue to view or /post to post next one.",
                reply_markup=ReplyKeyboardRemove()
            )
        else:
            await update.message.reply_text(
                "❌ No viral content found. Try another category.",
                reply_markup=ReplyKeyboardRemove()
            )
        return
    
    # Handle Instagram links
    if 'instagram.com' in message_text:
        await process_instagram_link(update, context, message_text)
    else:
        await update.message.reply_text(
            "💡 Send me:\n"
            "• Instagram link for quick post\n"
            "• /find to search viral content\n"
            "• /autopilot to enable auto-posting"
        )

async def process_instagram_link(update: Update, context: ContextTypes.DEFAULT_TYPE, url):
    """Process Instagram link for quick posting"""
    can_post, message = safety_manager.can_post()
    if not can_post:
        await update.message.reply_text(f"⚠️ {message}\n\nUse /queue to add to queue instead.")
        return
    
    await update.message.reply_text("⏳ Processing...")
    
    try:
        shortcode = extract_ig_shortcode(url)
        if not shortcode:
            await update.message.reply_text("❌ Invalid Instagram link!")
            return
        
        # Download
        await update.message.reply_text("📥 Downloading...")
        video_path, original_caption, error = download_ig_video(shortcode)
        
        if error or not video_path:
            await update.message.reply_text(f"❌ {error or 'Download failed'}")
            return
        
        # Ask for category
        keyboard = [
            ['Viral 🔥', 'Funny 😂', 'Motivation 💪'],
            ['Dance 💃', 'Food 🍔', 'Fashion 👗']
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True)
        
        context.user_data['quick_post_path'] = video_path
        context.user_data['quick_post_shortcode'] = shortcode
        context.user_data['awaiting_quick_category'] = True
        
        await update.message.reply_text(
            "✅ Downloaded!\n\nSelect category:",
            reply_markup=reply_markup
        )
        
    except Exception as e:
        logger.error(f"Error: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")

async def handle_quick_post_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle quick post category selection"""
    if not context.user_data.get('awaiting_quick_category'):
        return
    
    context.user_data['awaiting_quick_category'] = False
    category = update.message.text.lower().split()[0]
    
    video_path = context.user_data['quick_post_path']
    shortcode = context.user_data['quick_post_shortcode']
    
    # Generate caption
    caption = caption_engine.generate(category, username=INSTAGRAM_USERNAME)
    
    # Post
    await update.message.reply_text("📤 Posting...", reply_markup=ReplyKeyboardRemove())
    success, result = post_to_instagram(video_path, caption)
    
    if success:
        engagement_tracker.save_post(result, category, caption, shortcode)
        stats = safety_manager.get_stats()
        
        await update.message.reply_text(
            f"✅ Posted!\n\n"
            f"📊 Today: {stats['posts_today']}/{SAFETY_LIMITS['max_posts_per_day']}\n"
            f"⏰ Next in {SAFETY_LIMITS['min_post_interval']//3600}h"
        )
    else:
        await update.message.reply_text(f"❌ Failed: {result}")
    
    # Cleanup
    import shutil
    shutil.rmtree(f"downloads/{shortcode}", ignore_errors=True)
    context.user_data.clear()

# ========== MAIN ==========
def main():
    """Run bot"""
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN not set!")
        return
    
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Commands
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("autopilot", enable_autopilot))
    application.add_handler(CommandHandler("stop", disable_autopilot))
    application.add_handler(CommandHandler("find", find_content))
    application.add_handler(CommandHandler("queue", view_queue))
    application.add_handler(CommandHandler("post", manual_post))
    application.add_handler(CommandHandler("stats", show_stats))
    application.add_handler(CommandHandler("safety", safety_info))
    application.add_handler(CommandHandler("help", help_command))
    
    # Message handler
    async def message_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if context.user_data.get('awaiting_quick_category'):
            await handle_quick_post_category(update, context)
        else:
            await handle_message(update, context)
    
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_router))
    
    logger.info("🤖 BOT STARTED - Autopilot Ready!")
    logger.info(f"📊 Safety limits: {SAFETY_LIMITS['max_posts_per_day']} posts/day")
    logger.info(f"⏰ Auto-post times: {AUTO_POST_TIMES}")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
