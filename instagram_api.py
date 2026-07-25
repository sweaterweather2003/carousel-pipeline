import os
import time
import requests

IG_USER_ID = os.getenv("IG_USER_ID")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
API_VERSION = "v25.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}/{IG_USER_ID}"

def deploy_carousel(image_urls, caption):
    item_ids = []
    
    for url in image_urls:
        payload = {
            "image_url": url,
            "is_carousel_item": "true",
            "access_token": ACCESS_TOKEN
        }
        res = requests.post(f"{BASE_URL}/media", data=payload).json()
        if "id" not in res:
            print(f"Error creating item: {res}")
            return False
        item_ids.append(res["id"])
        
    time.sleep(5)
    
    carousel_payload = {
        "media_type": "CAROUSEL",
        "children": ",".join(item_ids),
        "caption": caption,
        "access_token": ACCESS_TOKEN
    }
    res2 = requests.post(f"{BASE_URL}/media", data=carousel_payload).json()
    if "id" not in res2:
        print(f"Error creating carousel: {res2}")
        return False
    
    carousel_id = res2["id"]
    time.sleep(5)
    
    publish_payload = {
        "creation_id": carousel_id,
        "access_token": ACCESS_TOKEN
    }
    res3 = requests.post(f"{BASE_URL}/media_publish", data=publish_payload).json()
    if "id" not in res3:
        print(f"Error publishing: {res3}")
        return False
        
    return True