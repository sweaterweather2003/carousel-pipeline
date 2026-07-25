import os
import time
import requests
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class InstagramCarouselDeployer:
    def __init__(self, access_token: str, ig_user_id: str):
        self.access_token = access_token
        self.ig_user_id = ig_user_id
        self.base_url = "https://graph.facebook.com/v19.0"

    def _make_post_request(self, endpoint: str, payload: dict) -> dict:
        """Helper to make POST requests to the Graph API."""
        payload['access_token'] = self.access_token
        url = f"{self.base_url}/{endpoint}"
        response = requests.post(url, data=payload)
        
        if response.status_code != 200:
            logging.error(f"API Error: {response.json()}")
            raise Exception(f"Failed API call to {endpoint}")
            
        return response.json()

    def create_child_container(self, image_url: str) -> str:
        """Step 1: Upload a single image as a carousel child."""
        logging.info(f"Creating child container for image: {image_url}")
        payload = {
            'image_url': image_url,
            'is_carousel_item': 'true'
        }
        res = self._make_post_request(f"{self.ig_user_id}/media", payload)
        return res['id']

    def wait_for_container_processing(self, container_id: str, max_retries: int = 10):
        """Step 2: Poll the API until the container is fully processed by Meta."""
        logging.info(f"Polling status for container {container_id}...")
        url = f"{self.base_url}/{container_id}?fields=status_code&access_token={self.access_token}"
        
        for attempt in range(max_retries):
            response = requests.get(url).json()
            status = response.get('status_code', 'UNKNOWN')
            
            if status == 'FINISHED':
                logging.info(f"Container {container_id} is FINISHED.")
                return True
            elif status == 'ERROR':
                raise Exception(f"Container {container_id} failed processing.")
                
            logging.info(f"Status is {status}. Waiting 5 seconds... (Attempt {attempt+1}/{max_retries})")
            time.sleep(5)
            
        raise TimeoutError(f"Container {container_id} timed out during processing.")

    def create_parent_container(self, child_ids: list, caption: str) -> str:
        """Step 3: Assemble children into a parent carousel."""
        logging.info("Creating parent carousel container...")
        payload = {
            'media_type': 'CAROUSEL',
            'children': ','.join(child_ids),
            'caption': caption
        }
        res = self._make_post_request(f"{self.ig_user_id}/media", payload)
        return res['id']

    def publish_carousel(self, parent_container_id: str) -> str:
        """Step 4: Publish the parent container to the feed."""
        logging.info(f"Publishing carousel {parent_container_id} to Instagram...")
        payload = {
            'creation_id': parent_container_id
        }
        res = self._make_post_request(f"{self.ig_user_id}/media_publish", payload)
        return res['id']

    def deploy(self, image_urls: list, caption: str):
        """Orchestrates the entire headless deployment process."""
        try:
            # 1. Create Child Containers
            child_ids = []
            for url in image_urls:
                child_id = self.create_child_container(url)
                child_ids.append(child_id)
                
            # 2. Wait for all children to process
            for child_id in child_ids:
                self.wait_for_container_processing(child_id)
                
            # 3. Create Parent Container
            parent_id = self.create_parent_container(child_ids, caption)
            
            # 4. Wait for parent to process
            self.wait_for_container_processing(parent_id)
            
            # 5. Publish
            ig_post_id = self.publish_carousel(parent_id)
            logging.info(f"SUCCESS! Carousel published. Post ID: {ig_post_id}")
            return ig_post_id
            
        except Exception as e:
            logging.error(f"Deployment failed: {str(e)}")
            return None