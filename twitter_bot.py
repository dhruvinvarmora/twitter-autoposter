import tweepy
from openai import OpenAI
import random
import time
import schedule
import os
from dotenv import load_dotenv
import logging
import requests
from bs4 import BeautifulSoup

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='twitter_bot.log'
)

class TwitterAutoPoster:
    def __init__(self):
        print("\n=== Initializing TwitterAutoPoster ===")
        load_dotenv()
        print("Loaded environment variables")
        self.setup_clients()
        self.nitter_instances = [
            "https://nitter.net",
            "https://nitter.it",
            "https://nitter.unixfox.eu"
        ]
        print("Using multiple Nitter instances as fallback")
        
    def setup_clients(self):
        """Initialize API clients with error handling"""
        print("\nSetting up API clients...")
        try:
            # Twitter Client v2
            print("Initializing Twitter API v2 client...")
            self.twitter_api = tweepy.Client(
                consumer_key=os.getenv('TWITTER_CONSUMER_KEY'),
                consumer_secret=os.getenv('TWITTER_CONSUMER_SECRET'),
                access_token=os.getenv('TWITTER_ACCESS_TOKEN'),
                access_token_secret=os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
            )
            
            # Initialize OpenAI only if API key is available
            if os.getenv('OPENAI_API_KEY'):
                print("Initializing OpenAI client...")
                self.openai = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            else:
                print("OpenAI API key not found - using simple generation")
                self.openai = None
            
        except Exception as e:
            error_msg = f"Initialization failed: {str(e)}"
            print(error_msg)
            logging.error(error_msg)
            raise

    def get_trending_topics(self):
        """Fetch current trending topics with multiple fallbacks"""
        print("\nFetching trending topics...")
        
        # Try multiple Nitter instances
        for instance in self.nitter_instances:
            trends = self._scrape_trends(instance)
            if trends:
                return trends
                
        # Final fallback to curated trends
        print("All scraping attempts failed - using fallback trends")
        return [
            "Technology News",
            "Climate Change",
            "Space Exploration",
            "Financial Markets",
            "Renewable Energy"
        ]

    def _scrape_trends(self, instance_url):
        """Web scrape trending topics from a Nitter instance"""
        try:
            print(f"Attempting to scrape from {instance_url}...")
            url = f"{instance_url}/trends"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            trends = []
            for item in soup.select('.trend-item'):
                name_element = item.find('a')
                if name_element:
                    name = name_element.text.strip()
                    if name and not name.startswith(('#', '$')):
                        trends.append(name)
            
            if trends:
                top_trends = trends[:5]  # Return fewer but higher quality trends
                print(f"Found {len(top_trends)} trends via {instance_url}")
                return top_trends
                
        except Exception as e:
            print(f"Scraping failed from {instance_url}: {str(e)}")
        return []

    def generate_post(self, trend):
        """Generate content with multiple fallback methods"""
        print(f"\nGenerating post about: {trend}")
        
        # 1. First try OpenAI if available
        if self.openai:
            try:
                print("Trying OpenAI...")
                prompt = f"Create a Twitter thread about {trend} with 2-3 tweets"
                response = self.openai.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7,
                    max_tokens=300
                )
                content = response.choices[0].message.content
                print("Generated content successfully with OpenAI")
                return self._format_thread(content)
            except Exception as e:
                print(f"OpenAI failed: {str(e)}")
        
        # 2. Fallback to simple template
        return self._simple_generation(trend)

    def _simple_generation(self, trend):
        """Basic content generation without AI"""
        print("Using simple content generation")
        clean_trend = trend.replace('#', '').replace('$', '')
        hashtag = clean_trend.replace(' ', '')
        return [
            f"Interesting developments in {clean_trend} today!",
            f"What are your thoughts on recent {clean_trend} news?",
            f"#{hashtag} #News"
        ]

    def post_thread(self, tweets):
        """Post a thread to Twitter with enhanced error handling"""
        print("\nPosting thread to Twitter...")
        try:
            # Verify we have at least one tweet
            if not tweets or len(tweets) == 0:
                print("No tweets to post")
                return False
                
            # First tweet
            print("Posting initial tweet...")
            response = self.twitter_api.create_tweet(text=tweets[0])
            parent_id = response.data['id']
            print(f"First tweet posted (ID: {parent_id})")
            
            # Additional tweets as replies
            for i, tweet in enumerate(tweets[1:], 2):
                time.sleep(2)  # Rate limiting
                print(f"Posting reply tweet {i}...")
                response = self.twitter_api.create_tweet(
                    text=tweet,
                    in_reply_to_tweet_id=parent_id
                )
                print(f"Reply tweet {i} posted (ID: {response.data['id']})")
            
            print("Thread posted successfully!")
            return True
            
        except tweepy.TweepyException as e:
            error_msg = f"Twitter API error: {str(e)}"
            print(error_msg)
            logging.error(error_msg)
            
            # Check for specific error codes
            if "403" in str(e):
                print("Please verify your Twitter app has write permissions")
            elif "429" in str(e):
                print("Rate limited - waiting before retrying")
                time.sleep(60)
                
            return False
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            print(error_msg)
            logging.error(error_msg)
            return False

    def daily_routine(self):
        """Complete daily posting workflow with error handling"""
        print("\n=== Starting daily routine ===")
        
        try:
            print("Step 1: Getting trending topics...")
            trends = self.get_trending_topics()
            print(f"Available trends: {trends}")
            
            selected_trend = random.choice(trends)
            print(f"Selected trend: {selected_trend}")
            
            print("Generating post content...")
            tweets = self.generate_post(selected_trend)
            print(f"Generated tweets: {tweets}")
            
            if not tweets:
                print("No content generated - skipping post")
                return False
                
            print("Posting thread...")
            success = self.post_thread(tweets)
            print(f"Posting {'succeeded' if success else 'failed'}")
            
            return success
            
        except Exception as e:
            error_msg = f"Daily routine failed: {str(e)}"
            print(error_msg)
            logging.error(error_msg)
            return False
        finally:
            print("=== Daily routine complete ===")

def run_scheduler():
    """Run the bot on a schedule"""
    print("=== Starting Twitter Auto-Poster ===")
    bot = TwitterAutoPoster()
    
    # Immediate test post
    print("\nRunning initial test...")
    bot.daily_routine()
    
    # Schedule daily posting at 9AM UTC
    print("\nSetting up daily schedule (09:00 UTC)...")
    schedule.every().day.at("09:00").do(bot.daily_routine)
    
    print("\n=== Entering main loop ===")
    print("Press Ctrl+C to stop")
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    print("=== Script execution started ===")
    try:
        run_scheduler()
    except KeyboardInterrupt:
        print("\nShutting down gracefully...")
    except Exception as e:
        print(f"Fatal error: {str(e)}")
    finally:
        print("=== Script execution ended ===")