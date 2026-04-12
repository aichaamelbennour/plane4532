import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", layout="wide")

# --- مصفوفة المناطق المناخية (Zones) حسب الولايات ---
# التقسيم الرسمي لـ CNERIB
ZONE_MAP = {
    "Zone A": ["06", "15", "16", "18", "21", "23", "31", "35", "42"], # الساحل
    "Zone B": ["02", "09", "10", "13", "22", "24", "25", "26", "27", "29", "43", "44", "46", "48"], # الهضاب
    "Zone C": ["01", "03", "05", "07", "08", "11", "12", "14", "17", "19", "20", "28", "30", "32", "33", "34", "36", "37", "38", "39", "40", "41", "45", "47"] # الأطلس الصحراوي والجنوب
}

def get_zone(wilaya_id):
    w_id = str(wilaya_id).zfill(2)
    for zone, wilayas in ZONE_MAP.items():
        if w_id in wilayas: return zone
    return "Zone B" # قيمة افتراضية

# --- تحميل البيانات ---
@st.cache_data
def load_data():
    if os.path.exists('communes_enriched.json'):
        with open('communes_enriched.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

communes = load_data()

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'location': "الموقع والتقسيم المناخي",
        'dims': "أبعاد الهيكل",
        'materials': "المواد والطبقات",
        'map_type': "رؤية القمر الصناعي",
        'calc': "إجراء التحليل التقني",
        'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'location': "Localisation & Zonage",
        'dims': "Dimensions de la Structure",
        'materials': "Matériaux & Couches",
        'map_type': "Vue Satellite",
        'calc': "Lancer l'Analyse",
        'dir': 'ltr'
    },
    'en': {
        'title': "Building Thermal Analyzer (DTR C 3.2/4)",
        'location': "Location & Zoning",
        'dims': "Structure Dimensions",
        'materials': "Materials & Layers",
        'map_type': "Satellite View",
        'calc': "Run Analysis",
        'dir': 'ltr'
    }
}
L = texts[st.session_state.lang]

# --- تصميم CSS احترافي ---
st.markdown(f"""
    <style>
    .main {{ direction: {L['dir']}; background-color: #0b120b; color: white; }}
    .header-box {{
        background: linear-gradient(90deg, #006233 0%, #004d28 100%);
        padding: 25px; border-radius: 15px; text-align: center;
        border-bottom: 5px solid #d21034; margin-bottom: 25px;
    }}
    .input-card {{
        background: #1a251a; padding: 20px; border-radius: 12px;
        border-left: 5px solid #006233; margin-bottom: 15px;
    }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
    </div>
""", unsafe_allow_html=True)

# --- واجهة المستخدم ---
with st.sidebar:
    st.write("### Language / اللغة")
    st.session_state.lang = st.radio("Select", ['ar', 'fr', 'en'], label_visibility="collapsed")

col_left, col_right = st.columns([1, 1.3], gap="large")

with col_left:
    st.markdown(f"### {L['location']}")
    with st.container():
        st.markdown('<div class="input-card">', unsafe_allow_html=True)
        # اختيار الولاية بالاسم لسهولة الاستخدام
        w_list = sorted(list(set([c['wilaya_id'] for c in communes])), key=int)
        sel_w = st.selectbox("Wilaya ID", w_list)
        
        # تصفية البلديات
        relevant_c = [c for c in communes if c['wilaya_id'] == sel_w]
        c_names = [c['ar_name'] if st.session_state.lang == 'ar' else c['name'] for c in relevant_c]
        sel_c_name = st.selectbox("Commune", c_names)
        
        curr_c = next(c for c in relevant_c if (c['ar_name'] if st.session_state.lang == 'ar' else c['name']) == sel_c_name)
        
        # جلب المنطقة والارتفاع
        zone = get_zone(sel_w)
        st.success(f"📌 {zone} | Elevation: {curr_c['elevation']} m")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"### {L['dims']}")
    with st.container():
        st.markdown('<div class="input-card">', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        h = c1.number_input("H (m)", 1.0, 50.0, 3.0)
        w = c2.number_input("W (m)", 1.0, 100.0, 10.0)
        l = c3.number_input("L (m)", 1.0, 100.0, 15.0)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"### {L['materials']}")
    with st.container():
        st.markdown('<div class="input-card">', unsafe_allow_html=True)
        st.selectbox("Material", ["Béton armé", "Brique creuse 8 trous", "Pierre naturelle", "Polystyrène"])
        st.slider("Thickness (cm)", 5, 40, 20)
        st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    # --- حل مشكلة الخريطة ---
    # بعض البلديات في ملفك لديها Latitude (خط عرض) قيمته حوالي 0 أو 2، بينما الجزائر تبدأ من 18
    # هذا يعني أن الإحداثيات مقلوبة (Long مكان Lat)
    lat_raw = float(curr_c['latitude'])
    lon_raw = float(curr_c['longitude'])
    
    # تصحيح ذكي: إذا كانت القيمة الأولى صغيرة جداً، فهي غالباً خط الطول
    if lat_raw < 15: 
        lat, lon = lon_raw, lat_raw
    else:
        lat, lon = lat_raw, lon_raw

    st.markdown(f"### {L['map_type']}")
    # استخدام صور الأقمار الصناعية من Esri
    m = folium.Map(location=[lat, lon], zoom_start=13, 
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', 
                   attr='Esri Satellite')
    folium.Marker([lat, lon], popup=sel_c_name).add_to(m)
    folium_static(m, width=750, height=500)

    if st.button(L['calc'], use_container_width=True):
        st.info("تم البدء في تحليل التبادل الحراري بناءً على معايير المنطقة المحددة.")
