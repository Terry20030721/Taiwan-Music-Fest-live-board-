import streamlit as st
import pandas as pd
from datetime import datetime, timedelta, timezone
from PIL import Image, ImageDraw
import os

import importlib
import festival_data
importlib.reload(festival_data)
from festival_data import SCHEDULE_DATA, MAP_LOCATIONS, STAGES

st.set_page_config(
    page_title="2026 台灣祭 | 導覽小幫手",
    page_icon="🎸",
    layout="wide",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;700;900&display=swap');

html, body, [class*="css"]  {
    font-family: 'Noto Sans TC', sans-serif;
}

.main-title {
    font-size: 3rem;
    font-weight: 900;
    color: #fff;
    text-transform: uppercase;
    text-shadow: 0 0 10px #ff007f, 0 0 20px #ff007f, 0 0 40px #ff007f;
    margin-bottom: 2rem;
    text-align: center;
    letter-spacing: 2px;
}

.glass-card {
    background: rgba(30, 30, 40, 0.6);
    backdrop-filter: blur(10px);
    border-radius: 15px;
    padding: 20px;
    border: 1px solid rgba(255, 255, 255, 0.1);
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    margin-bottom: 20px;
    transition: transform 0.3s ease;
}

.now-playing-title { color: #00e5ff; font-weight: 700; margin-bottom: 15px; }
.next-playing-title { color: #ffaa00; font-weight: 700; margin-bottom: 15px; }

.badge-stage {
    display: inline-block;
    padding: 4px 10px;
    border-radius: 12px;
    font-size: 0.85rem;
    font-weight: bold;
    color: #fff;
    background: linear-gradient(135deg, #6e8efb, #a777e3);
    margin-bottom: 10px;
}

.empty-state {
    color: #888;
    font-style: italic;
    font-size: 0.9rem;
}
</style>
""", unsafe_allow_html=True)

df_schedule = pd.DataFrame(SCHEDULE_DATA)
df_schedule['start_dt'] = pd.to_datetime(df_schedule['date'] + ' ' + df_schedule['start_time'])
df_schedule['end_dt'] = pd.to_datetime(df_schedule['date'] + ' ' + df_schedule['end_time'])

def generate_ics(artist, stage, start_dt, end_dt):
    start_str = start_dt.strftime("%Y%m%dT%H%M00")
    end_str = end_dt.strftime("%Y%m%dT%H%M00")
    ics = (
        "BEGIN:VCALENDAR\r\n"
        "VERSION:2.0\r\n"
        "PRODID:-//2026 Taiwan Music Festival//EN\r\n"
        "BEGIN:VEVENT\r\n"
        f"SUMMARY:【2026台灣祭】{artist}\r\n"
        f"DTSTART:{start_str}\r\n"
        f"DTEND:{end_str}\r\n"
        f"LOCATION:{stage}\r\n"
        f"DESCRIPTION:準備好！{artist} 即將在 {stage} 演出！\\n\\n包含 10 分鐘前鬧鐘提醒。\r\n"
        "BEGIN:VALARM\r\n"
        "TRIGGER:-PT10M\r\n"
        "ACTION:DISPLAY\r\n"
        "DESCRIPTION:即將開唱提醒\r\n"
        "END:VALARM\r\n"
        "END:VEVENT\r\n"
        "END:VCALENDAR"
    )
    return ics

st.sidebar.title("🎸 2026 台灣祭")
st.sidebar.markdown("探索墾丁最強獨立音樂季。")

st.sidebar.header("⏱️ 時間模式")
use_real_time = st.sidebar.checkbox("使用當前現實時間", value=True, help="勾選後自動抓取系統時間，適合上線後活動當天使用！")

if use_real_time:
    # 確保無論伺服器時區為何（部署時常為 UTC），都能取得精準的台灣時間 (UTC+8)
    tw_time = datetime.now(timezone.utc) + timedelta(hours=8)
    current_simulated_time = tw_time.replace(tzinfo=None)
    st.sidebar.success(f"目前抓取真實時間：{current_simulated_time.strftime('%Y-%m-%d %H:%M')}")
else:
    st.sidebar.caption("模擬測試模式（活動前預覽使用）")
    test_date = st.sidebar.date_input("選擇日期", value=datetime(2026, 4, 3))
    test_time = st.sidebar.time_input("選擇時間", value=datetime.strptime("14:30", "%H:%M").time())
    current_simulated_time = datetime.combine(test_date, test_time)

menu = st.sidebar.radio("導覽清單", ["即時演出追蹤 (Now & Next)", "完整節目表", "場域配置圖"])

st.markdown('<div class="main-title">2026 台灣祭 | 導覽小幫手</div>', unsafe_allow_html=True)

if menu == "即時演出追蹤 (Now & Next)":
    st.markdown("### 📡 Live 戰報")
    st.write(f"**目前時間 (模擬)：** `{current_simulated_time.strftime('%Y-%m-%d %H:%M')}`")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h3 class="now-playing-title">🔥 正在演出 (Now Playing)</h3>', unsafe_allow_html=True)
        # 確保列出所有五大舞台
        for stage in STAGES:
            stage_playing = df_schedule[
                (df_schedule['stage'] == stage) &
                (df_schedule['start_dt'] <= current_simulated_time) &
                (df_schedule['end_dt'] > current_simulated_time)
            ]
            
            if not stage_playing.empty:
                row = stage_playing.iloc[0]
                st.markdown(f"""
                <div class="glass-card">
                    <div class="badge-stage">{stage}</div>
                    <h2>{row['artist']}</h2>
                    <p>🕒 {row['start_time']} - {row['end_time']}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="glass-card" style="opacity: 0.7;">
                    <div class="badge-stage" style="background: #555;">{stage}</div>
                    <h3 class="empty-state">目前無樂團演出 / 換場中</h3>
                </div>
                """, unsafe_allow_html=True)

    with col2:
        st.markdown('<h3 class="next-playing-title">⏩ 下場準備 (Next Up)</h3>', unsafe_allow_html=True)
        current_date_str = current_simulated_time.strftime('%Y-%m-%d')
        for stage in STAGES:
            stage_future = df_schedule[
                (df_schedule['stage'] == stage) & 
                (df_schedule['start_dt'] > current_simulated_time) &
                (df_schedule['date'] == current_date_str)
            ].sort_values('start_dt')
            
            if not stage_future.empty:
                row = stage_future.iloc[0]
                st.markdown(f"""
                <div class="glass-card" style="border-left: 4px solid #ffaa00;">
                    <div class="badge-stage" style="background: linear-gradient(135deg, #f6d365, #fda085);">{stage}</div>
                    <h3>{row['artist']}</h3>
                    <p>🕒 {row['start_time']} - {row['end_time']}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                 st.markdown(f"""
                <div class="glass-card" style="border-left: 4px solid #555; opacity: 0.7;">
                    <div class="badge-stage" style="background: #555;">{stage}</div>
                    <h3 class="empty-state">今日已無後續演出</h3>
                </div>
                """, unsafe_allow_html=True)

elif menu == "完整節目表":
    st.markdown("### 📅 演出時刻表")
    day_filter = st.selectbox("選擇日期", ["Day 1 (4/3)", "Day 2 (4/4)", "Day 3 (4/5)"])
    
    basedir = os.path.dirname(__file__)
    st.write(f"您選擇了：**{day_filter}**")
    
    if "Day 1" in day_filter:
        img_path = os.path.join(basedir, "assets", "DAY1.jpg")
        if os.path.exists(img_path):
            st.image(Image.open(img_path), use_container_width=True)
        else:
            st.warning("尚無 Day 1 圖片檔案。請確認圖片已複製至 assets/DAY1.jpg。")
    elif "Day 2" in day_filter:
        img_path = os.path.join(basedir, "assets", "DAY2.jpg")
        if os.path.exists(img_path):
            st.image(Image.open(img_path), use_container_width=True)
        else:
            st.warning("尚無 Day 2 圖片檔案。請確認圖片已複製至 assets/DAY2.jpg。")
    elif "Day 3" in day_filter:
        img_path = os.path.join(basedir, "assets", "DAY3.jpg")
        if os.path.exists(img_path):
            st.image(Image.open(img_path), use_container_width=True)
        else:
            st.warning("尚無 Day 3 圖片檔案。請確認圖片已複製至 assets/DAY3.jpg。")
        
    st.markdown("---")
    
    filtered_df = df_schedule.copy()
    if "Day 1" in day_filter: filtered_df = filtered_df[filtered_df['date'] == "2026-04-03"]
    if "Day 2" in day_filter: filtered_df = filtered_df[filtered_df['date'] == "2026-04-04"]
    if "Day 3" in day_filter: filtered_df = filtered_df[filtered_df['date'] == "2026-04-05"]

    st.markdown("### ⏰ 專屬演出提醒設定")
    selected_artist = st.selectbox("選擇你想追蹤的樂團，一鍵加入手機行事曆（含10分鐘前鬧鐘）：", ["請選擇"] + list(filtered_df['artist'].unique()))
    if selected_artist != "請選擇":
        artist_events = filtered_df[filtered_df['artist'] == selected_artist]
        for _, evt in artist_events.iterrows():
            ics_data = generate_ics(evt['artist'], evt['stage'], evt['start_dt'], evt['end_dt'])
            st.download_button(
                label=f"加入行事曆：{evt['date']} {evt['start_time']} @ {evt['stage']}",
                data=ics_data,
                file_name=f"TMF_{evt['artist']}.ics",
                mime="text/calendar",
                key=f"dl_full_{evt['artist']}_{evt['start_time']}"
            )
            
    st.markdown("#### 當日節目表清單")
    st.dataframe(filtered_df[['date', 'stage', 'start_time', 'end_time', 'artist']].sort_values(['date', 'start_time']), hide_index=True)

elif menu == "場域配置圖":
    st.markdown("### 🗺️ 場域配置圖")
    
    map_path = os.path.join(os.path.dirname(__file__), "assets", "map.png")
    
    if os.path.exists(map_path):
        img = Image.open(map_path).convert("RGBA")
        st.image(img, caption="2026 台灣祭場域配置圖", use_container_width=True)
    else:
        st.warning("⚠️ 找不到地圖圖片，請確認 assets/map.png 是否存在。")
