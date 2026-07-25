import os
import logging
from dotenv import load_dotenv

load_dotenv()

# Instagram API Credentials
IG_ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN")
IG_USER_ID = os.getenv("IG_USER_ID")

# Pipeline Configuration Defaults
MAX_RETRIES = int(os.getenv("MAX_RETRIES", 10))
POLL_DELAY_SECONDS = int(os.getenv("POLL_DELAY_SECONDS", 5))

# Validation check before the app boots
if not IG_ACCESS_TOKEN:
    logging.error("IG_ACCESS_TOKEN is missing from the environment.")
    raise ValueError("Missing IG_ACCESS_TOKEN. Check your .env file.")

if not IG_USER_ID:
    logging.error("IG_USER_ID is missing from the environment.")
    raise ValueError("Missing IG_USER_ID. Check your .env file.")