# agents/views.py - WITH COMPREHENSIVE LOGGING

from django.shortcuts import render
import feedparser
from dataclasses import dataclass
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler('sports_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

@dataclass
class TrendResult:
    title: str
    summary: str
    impact: str

# Query counter
query_count = 0

def home(request):
    global query_count
    report = None
    
    if request.method == "POST":
        query_count += 1
        query = request.POST.get("prompt", "latest sports news")
        
        # Log query
        logger.info("="*80)
        logger.info(f"🔍 NEW QUERY #{query_count}: '{query}'")
        logger.info(f"⏰ Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"👤 User IP: {request.META.get('REMOTE_ADDR', 'Unknown')}")
        
        try:
            query_lower = query.lower()
            
            # Detect sport
            if any(word in query_lower for word in ['nba', 'basketball', 'lakers', 'warriors', 'celtics']):
                feed_url = 'http://www.espn.com/espn/rss/nba/news'
                feed_name = 'ESPN NBA'
                sport = 'NBA'
                logger.info(f"🏀 Sport Detected: {sport}")
            elif any(word in query_lower for word in ['nfl', 'football', 'patriots', 'cowboys', 'chiefs']):
                feed_url = 'http://www.espn.com/espn/rss/nfl/news'
                feed_name = 'ESPN NFL'
                sport = 'NFL'
                logger.info(f"🏈 Sport Detected: {sport}")
            elif any(word in query_lower for word in ['mlb', 'baseball', 'yankees', 'dodgers', 'red sox']):
                feed_url = 'http://www.espn.com/espn/rss/mlb/news'
                feed_name = 'ESPN MLB'
                sport = 'MLB'
                logger.info(f"⚾ Sport Detected: {sport}")
            elif any(word in query_lower for word in ['soccer', 'messi', 'ronaldo', 'premier league']):
                feed_url = 'http://www.espn.com/espn/rss/soccer/news'
                feed_name = 'ESPN Soccer'
                sport = 'Soccer'
                logger.info(f"⚽ Sport Detected: {sport}")
            elif any(word in query_lower for word in ['nhl', 'hockey', 'bruins', 'maple leafs']):
                feed_url = 'http://www.espn.com/espn/rss/nhl/news'
                feed_name = 'ESPN NHL'
                sport = 'NHL'
                logger.info(f"🏒 Sport Detected: {sport}")
            else:
                feed_url = 'http://www.espn.com/espn/rss/news'
                feed_name = 'ESPN Top Headlines'
                sport = 'General'
                logger.info(f"📰 Sport Detected: {sport} (No specific sport detected)")
            
            # Fetch from ESPN
            logger.info(f"📡 Fetching from: {feed_name}")
            logger.info(f"🔗 URL: {feed_url}")
            
            start_time = datetime.now()
            feed = feedparser.parse(feed_url)
            fetch_time = (datetime.now() - start_time).total_seconds()
            
            logger.info(f"⏱️  Fetch Time: {fetch_time:.2f} seconds")
            
            if feed.entries:
                entry = feed.entries[0]
                title = entry.get('title', 'No title')
                summary = entry.get('summary', 'No summary available')
                published = entry.get('published', 'Unknown date')
                
                logger.info(f"✅ SUCCESS! Found {len(feed.entries)} articles")
                logger.info(f"📰 Headline: {title}")
                logger.info(f"📅 Published: {published}")
                logger.info(f"📊 Summary Length: {len(summary)} characters")
                
                # Format response
                report = f"""
                <div style="line-height: 1.8;">
                    <strong style="font-size: 18px; display: block; margin-bottom: 12px;">{title}</strong>
                    <p style="margin-bottom: 10px; font-size: 15px;">{summary}</p>
                    <p style="font-size: 13px; color: #999; font-style: italic;">From {feed_name} - {published}</p>
                </div>
                """
                
                logger.info(f"✅ Query #{query_count} completed successfully")
            else:
                logger.warning(f"⚠️  No entries found in {feed_name}")
                report = "<p>No sports news available at the moment. Please try again.</p>"
                
        except Exception as e:
            logger.error(f"❌ ERROR in Query #{query_count}: {str(e)}")
            logger.exception("Full traceback:")
            report = f"<p>Error fetching news: {str(e)}</p>"
        
        finally:
            logger.info(f"🏁 Query #{query_count} processing complete")
            logger.info("="*80)
    
    return render(request, "index.html", {
        "report": report,
        "fallback": False,
        "gemini_used": False,
        "retriever_used": False,
        "total_queries": query_count,
    })