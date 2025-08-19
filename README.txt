TWITTER AUTO-POSTER SETUP GUIDE

1. GET API KEYS:
   - Twitter Developer Portal: https://developer.twitter.com/
   - OpenAI: https://platform.openai.com/api-keys

2. PYTHONANYWHERE SETUP:
   - Upload all files to your home directory
   - Create virtual environment:
     ```
     mkvirtualenv twitter-bot --python=python3.8
     pip install -r requirements.txt
     ```

3. SCHEDULE THE TASK:
   - Go to "Tasks" tab
   - Set up daily task:
     ```
     /home/yourusername/.virtualenvs/twitter-bot/bin/python /home/yourusername/twitter_bot.py
     ```
   - Schedule time (e.g. "09:00")

4. TESTING:
   - The script will post immediately on first run
   - Check your Twitter account
   - View logs in "twitter_bot.log"

5. TROUBLESHOOTING:
   - Check PythonAnywhere logs
   - Verify API keys in .env
   - Ensure task shows as "Running"