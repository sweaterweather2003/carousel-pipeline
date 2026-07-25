import os
import tempfile
from supabase import create_client, Client

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def upload_image_to_storage(file_bytes, filename):
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(file_bytes)
        tmp_path = tmp.name
    
    try:
        with open(tmp_path, "rb") as f:
            supabase.storage.from_("carousel-images").upload(
                file=f,
                path=filename,
                file_options={"content-type": "image/jpeg", "upsert": "false"}
            )
        url = supabase.storage.from_("carousel-images").get_public_url(filename)
        return url
    finally:
        os.remove(tmp_path)

def schedule_post(image_urls, caption, scheduled_at):
    data = {
        "image_urls": image_urls,
        "caption": caption,
        "scheduled_at": scheduled_at,
        "status": "Pending"
    }
    response = supabase.table("scheduled_posts").insert(data).execute()
    return response

def fetch_due_posts(current_time_iso):
    response = supabase.table("scheduled_posts").select("*").eq("status", "Pending").lte("scheduled_at", current_time_iso).execute()
    return response.data

def update_post_status(post_id, new_status):
    supabase.table("scheduled_posts").update({"status": new_status}).eq("id", post_id).execute()

def get_all_posts():
    response = supabase.table("scheduled_posts").select("*").order("scheduled_at", desc=True).execute()
    return response.data