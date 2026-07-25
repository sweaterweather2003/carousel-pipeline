import sys
import logging
from deployer import InstagramCarouselDeployer
import config
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    logging.info("Starting Headless Carousel Deployment Pipeline...")

    # Initialize the deployer using credentials loaded and validated in config.py
    deployer = InstagramCarouselDeployer(config.IG_ACCESS_TOKEN, config.IG_USER_ID)
    
    # Define the assets for the carousel. 
    # CRITICAL: These MUST be publicly accessible URLs. Local file paths will fail.
    images_to_post = [
        "https://your-s3-bucket.com/images/carousel-slide-1.jpg",
        "https://your-s3-bucket.com/images/carousel-slide-2.jpg",
        "https://your-s3-bucket.com/images/carousel-slide-3.jpg"
    ]
    
    caption = "Automated Headless Deployment \n\nBuilt entirely via the Graph API using Python."
    
    post_id = deployer.deploy(images_to_post, caption)
    
    if post_id:
        logging.info(f"Deployment successful! Post ID: {post_id}")
        sys.exit(0)
    else:
        logging.error("Deployment failed. Check the logs above for API error details.")
        sys.exit(1)

if __name__ == "__main__":
    main()