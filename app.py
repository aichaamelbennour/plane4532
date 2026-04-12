import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro 69", layout="wide")

# --- تحميل البيانات ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def get_comprehensive_wilayas():
    base = load_data('data_communes_algeria.json')
    if not base: return []
    wilayas = base.get('wilayas', [])
    zone_map = {}
    for z_file, z_name in [('communes_zone_A.json', 'A'), ('communes_zone_A1.json', 'A1'), 
                           ('communes_zone_B.json', 'B'), ('communes_zone_C.json', 'C')]:
        data = load_data(z_file)
        if data:
            for item in data:
                if 'id' in item: zone_map[item['id']] = z_name
    for w in wilayas:
        w['thermal_zone_winter'] = zone_map.get(w['id'], w.get('thermal_zone_winter', 'A'))
    return wilayas

wilayas_list = get_comprehensive_wilayas()
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- نظام اللغات والوضع ---
if 'lang' not in st.session_state: st.session_state.lang = 'fr'
if 'theme' not in st.session_state: st.session_state.theme = 'dark'

def set_lang(lang_code): st.session_state.lang = lang_code
def toggle_theme(): st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'

texts = {
    'ar': {
        'main_title': "نظام التحليل الحراري للمباني",
        'sub_title': "وحدة المطابقة التقنية DTR C 3.2/4",
        'location': "البيانات الجغرافية",
        'parois': "مواصفات الغلاف",
        'dimensions': "القياسات الهيكلية",
        'material': "المادة الإنشائية",
        'thickness': "السمك (cm)",
        'contact': "التلامس",
        'calc': "بدء التحليل",
        'result_u': "معامل U",
        'result_c': "المعيار",
        'compliant': "الحالة: مطابق",
        'non_compliant': "الحالة: غير مطابق",
        'map_title': "المسح الفضائي"
    },
    'fr': {
        'main_title': "SYSTEME D'ANALYSE THERMIQUE",
        'sub_title': "CONFORMITE DTR C 3.2/4",
        'location': "GEOGRAPHIE",
        'parois': "ENVELOPPE",
        'dimensions': "MESURES",
        'material': "MATERIAU",
        'thickness': "EPAISSEUR (cm)",
        'contact': "CONTACT",
        'calc': "ANALYSER",
        'result_u': "COEFFICIENT U",
        'result_c': "REFERENCE",
        'compliant': "STATUT: CONFORME",
        'non_compliant': "STATUT: NON CONFORME",
        'map_title': "SATELLITE"
    },
    'en': {
        'main_title': "THERMAL ANALYSIS SYSTEM",
        'sub_title': "COMPLIANCE DTR C 3.2/4",
        'location': "GEOGRAPHY",
        'parois': "ENVELOPE",
        'dimensions': "DIMENSIONS",
        'material': "MATERIAL",
        'thickness': "THICKNESS (cm)",
        'contact': "CONTACT",
        'calc': "ANALYZE",
        'result_u': "U COEFFICIENT",
        'result_c': "THRESHOLD",
        'compliant': "STATUS: COMPLIANT",
        'non_compliant': "STATUS: NON COMPLIANT",
        'map_title': "SATELLITE SCAN"
    }
}
L = texts[st.session_state.lang]

# --- تصميم الواجهة CSS ---
bg_color = "#002d1a" if st.session_state.theme == 'dark' else "#ffffff"
text_primary = "#ffffff" if st.session_state.theme == 'dark' else "#1a1a1a"
accent_color = "#00ff88" # فسفوري للتباين العالي

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700&display=swap');
    
    .stApp {{ background-color: {bg_color}; }}

    /* العنوان الرئيسي */
    .header-box {{
        background-color: #ffffff;
        border-top: 10px solid #006233;
        border-bottom: 8px solid #d21034;
        padding: 25px;
        text-align: center;
        margin-bottom: 30px;
        border-radius: 4px;
    }}
    .header-box h1 {{ color: #1a1a1a !important; font-family: 'JetBrains Mono', monospace; font-size: 30px; margin: 0; }}
    .header-box p {{ color: #006233 !important; font-weight: bold; margin-top: 5px; }}

    /* النصوص عالية التباين */
    h4 {{ color: {accent_color} !important; border-left: 6px solid #ffffff; padding-left: 12px; font-family: 'JetBrains Mono'; }}
    label {{ color: {text_primary} !important; font-weight: 800 !important; font-size: 15px !important; text-shadow: 1px 1px 2px rgba(0,0,0,0.5); }}
    
    /* إطارات الخريطة */
    .map-frame {{
        border: 5px solid #ffffff;
        box-shadow: 15px 15px 0px #d21034;
        margin-bottom: 25px;
        background: #000;
    }}

    /* أزرار Sidebar */
    [data-testid="stSidebar"] {{ background-color: #121212 !important; border-right: 2px solid #006233; }}
    .stButton>button {{
        border-radius: 0px !important;
        font-weight: 900 !important;
        text-transform: uppercase;
        width: 100%;
        background-color: #1a1a1a !important;
        color: {accent_color} !important;
        border: 1px solid {accent_color} !important;
    }}
    .stButton>button:hover {{
        background-color: {accent_color} !important;
        color: #000 !important;
    }}
    </style>
    
    <div class="header-box">
        <h1>{L['main_title']}</h1>
        <p>{L['sub_title']}</p>
    </div>
""", unsafe_allow_html=True)

# --- الجانب الأيسر (Sidebar) ---
with st.sidebar:
    st.markdown(f"<h2 style='color:white; text-align:center;'>CONTROL</h2>", unsafe_allow_html=True)
    st.divider()
    st.button("العربية", on_click=set_lang, args=('ar',))
    st.button("FRANÇAIS", on_click=set_lang, args=('fr',))
    st.button("ENGLISH", on_click=set_lang, args=('en',))
    st.divider()
    theme_btn_label = "☀️ DAY MODE" if st.session_state.theme == 'dark' else "🌙 NIGHT MODE"
    st.button(theme_btn_label, on_click=toggle_theme)
    st.divider()
    st.caption(f"SYSTEM_THEME: {st.session_state.theme.upper()}")

# --- التخطيط الرئيسي ---
col_map, col_data = st.columns([1.7, 1], gap="large")

with col_data:
    st.markdown(f"#### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang=='ar' else 'name']}" for w in wilayas_list]
            sel_w = st.selectbox("WILAYA_SELECTOR", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w)
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.code(f"LAT: {lat} | LON: {lon}\nTHERMAL_ZONE: {zone}", language="bash")

    st.markdown(f"#### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            rsi_rse = st.selectbox(L['contact'], [0.17, 0.22], format_func=lambda x: "EXTERNAL (0.17)" if x==0.17 else "INTERNAL (0.22)")

    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        target_c = 1.2
        if verification_data and 'c_parois_verticales' in verification_data:
            ref = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref.get(zone, 1.2)
        
        st.divider()
        st.metric(L['result_u'], f"{u_val:.4f} W/m²K")
        st.metric(L['result_c'], f"{target_c} W/m²K")
        
        is_ok = u_val <= target_c
        res_bg = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{res_bg}; color:white; padding:20px; text-align:center; font-weight:900; border:3px solid white; font-size:20px;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"#### {L['map_title']}")
    st.markdown('<div class="map-frame">', unsafe_allow_html=True)
    m = folium.Map(location=[lat, lon], zoom_start=15, 
                   tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}', 
                   attr='Google Satellite Hybrid')
    folium.CircleMarker([lat, lon], radius=15, color="#00ff88", weight=4, fill=True, fill_color="#d21034").add_to(m)
    folium_static(m, width=830, height=580)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['dimensions']}")
    with st.container(border=True):
        d1, d2 = st.columns(2)
        d1.number_input("HEIGHT (m)", 1.0, 50.0, 3.0)
        d2.number_input("WIDTH (m)", 1.0, 150.0, 10.0)
