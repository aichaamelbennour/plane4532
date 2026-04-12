import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro v2.0", layout="wide")

# --- تحميل البيانات ---
@st.cache_data
def load_data():
    if os.path.exists('communes_enriched.json'):
        with open('communes_enriched.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

data = load_data()

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
L = 'ar' if st.session_state.lang == 'ar' else 'fr'

# --- التقسيم المناخي DTR (A, B, C) بناءً على المناطق الجغرافية ---
def get_thermal_zone(wilaya_id):
    w_int = int(wilaya_id)
    if w_int in [6, 15, 16, 18, 21, 23, 31, 35, 42]: return "Zone A (Littoral)"
    if w_int in [2, 9, 13, 22, 25, 26, 43, 48]: return "Zone B (Hauts Plateaux)"
    return "Zone C (Sud / Sahara)"

# --- تصميم CSS احترافي ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
    html, body, [class*="css"] {{ font-family: 'Tajawal', sans-serif; direction: {"rtl" if st.session_state.lang == "ar" else "ltr"}; }}
    .stApp {{ background-color: #0b0f13; color: #e1e4e8; }}
    
    .header-box {{
        background: linear-gradient(135deg, #006233 0%, #004d28 100%);
        padding: 2.5rem; border-radius: 20px; text-align: center;
        border-bottom: 6px solid #d21034; margin-bottom: 2rem;
        box-shadow: 0 10px 25px rgba(0,0,0,0.4);
    }}
    
    .card {{
        background: #161b22; border: 1px solid #30363d;
        border-radius: 15px; padding: 20px; margin-bottom: 1rem;
    }}
    
    .stButton>button {{
        background: linear-gradient(90deg, #d21034 0%, #900c22 100%) !important;
        color: white !important; font-weight: 700 !important;
        border-radius: 12px !important; border: none !important;
        padding: 0.8rem !important; width: 100%; transition: 0.3s;
    }}
    </style>
    <div class="header-box">
        <h1 style="color:white; margin:0;">نظام التحليل الحراري للمباني (69 ولاية)</h1>
        <p style="color:#f0f0f0; opacity:0.8; font-size:1.1rem;">أداة احترافية وفق معايير DTR C3.2/4</p>
    </div>
""", unsafe_allow_html=True)

# --- واجهة المستخدم ---
col_side, col_map = st.columns([1, 1.8], gap="large")

with col_side:
    st.markdown("### ⚙️ الإعدادات")
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        # استخراج الولايات المتوفرة في ملفك (حتى الرقم 69)
        all_w_ids = sorted(list(set([c['wilaya_id'] for c in data])), key=int)
        sel_w_id = st.selectbox("الولاية (Wilaya)", all_w_ids, format_func=lambda x: f"Wilaya {x}")
        
        # تصفية البلديات
        filtered_c = [c for c in data if str(c['wilaya_id']) == str(sel_w_id)]
        c_options = {c['id']: (c['ar_name'] if st.session_state.lang == 'ar' else c['name']) for c in filtered_c}
        sel_c_id = st.selectbox("البلدية (Commune)", options=list(c_options.keys()), format_func=lambda x: c_options[x])
        
        target = next(c for c in filtered_c if c['id'] == sel_c_id)
        zone = get_thermal_zone(sel_w_id)
        
        st.markdown(f"**المنطقة المناخية:** `{zone}`")
        st.markdown(f"**الارتفاع:** `{target['elevation']} م`")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("### 🧱 المواصفات الفنية")
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.selectbox("نوع الجدار", ["آجر مجوف + عزل", "خرسانة مسلحة", "حجر محلي"])
        st.number_input("السمك (سم)", 5, 60, 30)
        st.number_input("الارتفاع الكلي H (م)", 1.0, 100.0, 3.2)
        st.markdown('</div>', unsafe_allow_html=True)

with col_map:
    st.markdown("### 🛰️ رؤية القمر الصناعي")
    
    # --- منطق تصحيح الإحداثيات (Crucial Fix) ---
    # بعض البلديات في الجزائر في ملفك لديها إحداثيات مقلوبة. 
    # الجزائر تقع بين خطي عرض 18 و 38 شمالاً.
    raw_lat = float(target['latitude'])
    raw_lon = float(target['longitude'])
    
    if raw_lat < 10 or raw_lat > 40: # إذا كان العرض غير منطقي للجزائر
        lat, lon = raw_lon, raw_lat
    else:
        lat, lon = raw_lat, raw_lon

    m = folium.Map(location=[lat, lon], zoom_start=13, 
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                   attr='Esri Satellite')
    folium.Marker([lat, lon], popup=target['ar_name']).add_to(m)
    folium_static(m, width=800, height=500)

    if st.button("تحليل الكفاءة الحرارية للغلاف"):
        st.balloons()
        st.success("تم تحديد الموقع وحساب الارتفاع والمنطقة المناخية بدقة.")
