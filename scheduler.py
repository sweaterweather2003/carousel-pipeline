import time
import threading
from datetime import datetime, timezone
import database
import instagram_api

def job_loop():
    while True:
        try:
            now_iso = datetime.now(timezone.utc).isoformat()
            due_posts = database.fetch_due_posts(now_iso)
            
            for post in due_posts:
                success = instagram_api.deploy_carousel(post["image_urls"], post["caption"])
                if success:
                    database.update_post_status(post["id"], "Published")
                else:
                    database.update_post_status(post["id"], "Failed")
        except Exception as e:
            print(f"Scheduler error: {e}")
            
        time.sleep(60)

def start_scheduler():
    thread = threading.Thread(target=job_loop, daemon=True)
    thread.start()