import streamlit as st
import time
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
import uuid

load_dotenv()
import database
import scheduler

@st.cache_resource
def init_scheduler():
    scheduler.start_scheduler()
    return True

init_scheduler()

st.set_page_config(page_title="Deployment Console", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700&family=Inter:wght@400;600&display=swap');
    
    h1, h2, h3, h4 {
        font-family: 'Playfair Display', serif !important;
        color: #000000 !important;
    }
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    .stButton>button {
        background-color: #000000;
        color: #FFFFFF;
        border-radius: 0px;
        border: none;
        padding: 0.75rem 1.5rem;
        font-weight: 600;
        width: 100%;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:hover {
        background-color: #333333;
        color: #FFFFFF;
    }
    .stTextInput>div>div>input, .stTextArea>div>div>textarea, .stDateInput>div>div>input, .stTimeInput>div>div>input {
        border-radius: 0px !important;
        border: 2px solid #000000 !important;
    }
    [data-testid="stHeader"] { background-color: transparent !important; }
</style>
""", unsafe_allow_html=True)

st.title("Headless Deployment Engine")
st.markdown("**AUTOMATED PIPELINE: TANTTU & WILRICH MYER**")

tab1, tab2 = st.tabs(["Schedule Campaign", "Deployment Timeline"])

with tab1:
    st.header("Schedule a Campaign")
    
    uploaded_files = st.file_uploader("Upload Media (JPEGs only, 4:5 or 1:1 ratio)", type=["jpg", "jpeg"], accept_multiple_files=True)
    caption = st.text_area("Post Caption")
    
    col1, col2 = st.columns(2)
    with col1:
        schedule_date = st.date_input("Deployment Date")
    with col2:
        time_slots = []
        start_time = datetime.strptime("00:00", "%H:%M")
        end_time = datetime.strptime("23:59", "%H:%M")
        delta = timedelta(minutes=5)

        current_time = start_time
        while current_time <= end_time:
            time_slots.append(current_time.strftime("%H:%M"))
            current_time += delta

        selected_time_str = st.selectbox(
            "Deployment Time (5-min intervals)",
            options=time_slots,
            index=0
        )
        schedule_time = datetime.strptime(selected_time_str, "%H:%M").time()
        
    if st.button("Schedule Deployment"):
        if not uploaded_files:
            st.error("Missing visual assets.")
        elif len(uploaded_files) > 10:
            st.error("Maximum 10 assets allowed per container.")
        else:
            with st.spinner("Processing assets and writing to database..."):
                local_dt = datetime.combine(schedule_date, schedule_time)
                local_dt = local_dt.replace(tzinfo=ZoneInfo("Asia/Kolkata"))
                utc_dt = local_dt.astimezone(timezone.utc)
                iso_time = utc_dt.isoformat()
                
                image_urls = []
                for file in uploaded_files:
                    file_bytes = file.read()
                    filename = f"{uuid.uuid4().hex}.jpg"
                    url = database.upload_image_to_storage(file_bytes, filename)
                    image_urls.append(url)
                
                database.schedule_post(image_urls, caption, iso_time)
                st.success(f"Campaign logged. Deployment scheduled for {local_dt.strftime('%Y-%m-%d %H:%M')}.")

with tab2:
    st.header("Timeline")
    if st.button("Refresh State"):
        pass 
        
    posts = database.get_all_posts()
    if not posts:
        st.info("No active deployments.")
    else:
        for post in posts:
            with st.container():
                st.markdown(f"**STATUS:** {post['status'].upper()} | **EXECUTION (UTC):** {post['scheduled_at']}")
                st.caption(post['caption'])
                cols = st.columns(min(len(post['image_urls']), 5))
                for idx, url in enumerate(post['image_urls'][:5]):
                    cols[idx].image(url, use_column_width=True)
                st.divider()
