import os
import time
import requests

IG_USER_ID = os.getenv("IG_USER_ID")
ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN")
API_VERSION = "v25.0"
BASE_URL = f"https://graph.facebook.com/{API_VERSION}/{IG_USER_ID}"

def wait_for_container(container_id, timeout=60):
    """Polls the Instagram container until its status is FINISHED or encounters an error."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        res = requests.get(
            f"https://graph.facebook.com/{API_VERSION}/{container_id}",
            params={"fields": "status_code", "access_token": ACCESS_TOKEN}
        ).json()
        
        status = res.get("status_code")
        if status == "FINISHED":
            return True
        elif status == "ERROR":
            print(f"Container processing failed: {res}")
            return False
        
        time.sleep(3)
        
    print(f"Container {container_id} timed out waiting for FINISHED status.")
    return False

def deploy_carousel(image_urls, caption):
    item_ids = []
    
    # Step 1: Create individual child containers and wait for them to finish processing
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
        
        child_id = res["id"]
        
        # Poll until Meta finishes processing this specific slide
        if not wait_for_container(child_id):
            return False
            
        item_ids.append(child_id)
        
    # Step 2: Create the parent carousel container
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
    
    # Poll until the carousel container itself is ready
    if not wait_for_container(carousel_id):
        return False
    
    # Step 3: Publish the carousel container
    publish_payload = {
        "creation_id": carousel_id,
        "access_token": ACCESS_TOKEN
    }
    res3 = requests.post(f"{BASE_URL}/media_publish", data=publish_payload).json()
    if "id" not in res3:
        print(f"Error publishing: {res3}")
        return False
        
    return True
