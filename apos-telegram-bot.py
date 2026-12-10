#!/usr/bin/env python3
"""
Apos Telegram Bot - Standalone Listener
Polls Telegram for messages and invokes Apos agent
"""

import os
import sys
import time
import json
import logging
import os
import subprocess
from datetime import datetime
import requests

# Configuration
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
POLL_INTERVAL = 3  # seconds
LOG_FILE = "/home/medy/Documents/apos-agent/logs/apos-telegram.log"
OFFSET_FILE = "/home/medy/Documents/apos-agent/.telegram_offset"

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AposTelegramBot:
    def __init__(self):
        self.base_url = f"https://api.telegram.org/bot{BOT_TOKEN}"
        self.offset = self.load_offset()
        logger.info(f"🤖 Apos Telegram Bot initialized (offset: {self.offset})")
    
    def load_offset(self):
        """Load last processed message offset"""
        try:
            if os.path.exists(OFFSET_FILE):
                with open(OFFSET_FILE, 'r') as f:
                    return int(f.read().strip())
        except Exception as e:
            logger.warning(f"Could not load offset: {e}")
        return 0
    
    def save_offset(self, offset):
        """Save last processed message offset"""
        try:
            with open(OFFSET_FILE, 'w') as f:
                f.write(str(offset))
        except Exception as e:
            logger.error(f"Could not save offset: {e}")
    
    def get_updates(self):
        """Get new messages from Telegram"""
        try:
            url = f"{self.base_url}/getUpdates"
            params = {
                'offset': self.offset + 1,
                'timeout': 30
            }
            response = requests.get(url, params=params, timeout=35)
            response.raise_for_status()
            data = response.json()
            
            if data.get('ok'):
                return data.get('result', [])
            else:
                logger.error(f"Telegram API error: {data}")
                return []
        except Exception as e:
            logger.error(f"Error getting updates: {e}")
            return []
    
    def send_message(self, chat_id, text, reply_to_message_id=None):
        """Send message to Telegram"""
        try:
            url = f"{self.base_url}/sendMessage"
            params = {
                'chat_id': chat_id,
                'text': text,
                'parse_mode': 'Markdown'
            }
            if reply_to_message_id:
                params['reply_to_message_id'] = reply_to_message_id
            
            response = requests.post(url, json=params, timeout=30)
            response.raise_for_status()
            logger.info(f"✅ Sent message to {chat_id}")
            return response.json()
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            return None
    
    def invoke_apos(self, message_text):
        """Invoke Apos agent with the message"""
        try:
            logger.info(f"🧠 Invoking Apos with: {message_text[:100]}...")
            
            # Use openclaw agent command (run from apos workspace)
            cmd = [
                '/home/medy/.nvm/versions/node/v22.22.0/bin/openclaw',
                'agent',
                '--agent', 'apos',
                '--message', message_text
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                cwd='/home/medy/Documents/apos-agent'  # Run from apos workspace
            )
            
            response = result.stdout.strip()
            if result.returncode != 0:
                logger.error(f"Apos error: {result.stderr}")
                response = f"⚠️ Error: {result.stderr.strip()}"
            
            return response
        except subprocess.TimeoutExpired:
            logger.error("Apos invocation timed out")
            return "⏱️ Response timed out. Please try again."
        except Exception as e:
            logger.error(f"Error invoking Apos: {e}")
            return f"❌ Error: {str(e)}"
    
    def process_message(self, message):
        """Process incoming message"""
        chat_id = message['chat']['id']
        message_id = message['message_id']
        text = message.get('text', '')
        
        if not text:
            logger.info(f"Skipping non-text message from {chat_id}")
            return
        
        logger.info(f"📩 Received from {chat_id}: {text[:100]}")
        
        # Invoke Apos
        response = self.invoke_apos(text)
        
        # Send response
        if response:
            self.send_message(chat_id, response, reply_to_message_id=message_id)
    
    def run(self):
        """Main polling loop"""
        logger.info("🚀 Starting Apos Telegram Bot polling loop...")
        self.send_message(CHAT_ID, "🤖 **Apos Bot Online!**\n\nI'm now listening for messages. Send me anything!")
        
        while True:
            try:
                updates = self.get_updates()
                
                for update in updates:
                    if 'message' in update:
                        message = update['message']
                        self.process_message(message)
                        self.offset = update['update_id']
                        self.save_offset(self.offset)
                
                # Sleep between polls
                time.sleep(POLL_INTERVAL)
                
            except KeyboardInterrupt:
                logger.info("🛑 Bot stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in polling loop: {e}")
                time.sleep(5)

if __name__ == '__main__':
    # Create logs directory
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    
    bot = AposTelegramBot()
    bot.run()
