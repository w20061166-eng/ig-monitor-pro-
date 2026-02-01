import os
import asyncio
import time
import threading
import requests
from flask import Flask
import telegram

# 1. 建立 Web 服務防止 Render 休眠
app = Flask(__name__)
@app.route('/')
def home(): return "Monitor is Live!"

def run_flask():
    app.run(host='0.0.0.0', port=os.environ.get('PORT', 8080))

# 2. 核心監控邏輯
async def monitor():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")
    target = os.environ.get("TARGET_PROFILE")
    api_key = os.environ.get("SCRAPER_API_KEY")
    
    bot = telegram.Bot(token=token)
    last_post_code = None

    print(f"🚀 專業版監控啟動！目標：{target}")

    while True:
        try:
            # 透過 ScraperAPI 抓取 IG 頁面
            proxy_url = f"http://api.scraperapi.com?api_key={api_key}&url=https://www.instagram.com/{target}/"
            response = requests.get(proxy_url, timeout=60 )
            
            if response.status_code == 200:
                content = response.text
                # 從網頁源碼中尋找最新貼文的 shortcode
                if 'href="/p/' in content:
                    current_code = content.split('href="/p/')[1].split('/')[0]
                    
                    if last_post_code is None:
                        last_post_code = current_code
                        print(f"初始定位成功: {current_code}")
                    elif current_code != last_post_code:
                        link = f"https://www.instagram.com/p/{current_code}/"
                        msg = f"<b>📸 {target} 新動態</b>\n\n🔗 <a href='{link}'>查看原文</a>"
                        await bot.send_message(chat_id=chat_id, text=msg, parse_mode='HTML' )
                        last_post_code = current_code
                        print(f"已轉發新貼文: {current_code}")
            
            print(f"[{time.strftime('%H:%M:%S')}] 巡邏完畢")
        except Exception as e:
            print(f"錯誤: {e}")
        
        # 每 5 分鐘檢查一次 (300秒)
        await asyncio.sleep(300)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()
    asyncio.run(monitor())
