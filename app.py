import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro 69", layout="wide")

# --- دالة تحميل البيانات ---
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

# --- نظام اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'fr'
def set_lang(lang_code): st.session_state.lang = lang_code

texts = {
    'ar': {
        'main_title': "نظام التحليل الطاقي والحراري للمباني",
        'sub_title': "منصة المطابقة مع المعيار DTR C 3.2/4 - الجزائر",
        'location': "المعطيات الجغرافية",
        'parois': "خصائص الغلاف الحراري",
        'dimensions': "القياسات الهيكلية",
        'material': "المادة الإنشائية",
        'thickness': "السمك (cm)",
        'contact': "محيط التلامس",
        'calc': "بدء المعالجة التقنية",
        'result_u': "معامل U الحالي",
        'result_c': "العتبة المرجعية",
        'compliant': "الحالة: مطابق للمعايير",
        'non_compliant': "الحالة: غير مطابق - يتطلب عزل",
        'map_title': "المسح الفضائي الرقمي"
    },
    'fr': {
        'main_title': "SYSTEME D'ANALYSE THERMIQUE",
        'sub_title': "CONFORMITE REGLEMENTAIRE DTR C 3.2/4 - ALGERIE",
        'location': "DONNEES GEOGRAPHIQUES",
        'parois': "SPECIFICATIONS ENVELOPPE",
        'dimensions': "MESURES STRUCTURELLES",
        'material': "MATERIAU",
        'thickness': "EPAISSEUR (cm)",
        'contact': "CONTACT",
        'calc': "LANCER L'ANALYSE",
        'result_u': "COEFFICIENT U",
        'result_c': "SEUIL REQUIS",
        'compliant': "STATUT: CONFORME",
        'non_compliant': "STATUT: NON CONFORME",
        'map_title': "SURVEILLANCE SATELLITAIRE"
    },
    'en': {
        'main_title': "THERMAL ANALYSIS SYSTEM",
        'sub_title': "REGULATORY COMPLIANCE DTR C 3.2/4 - ALGERIE",
        'location': "GEOGRAPHICAL DATA",
        'parois': "ENVELOPE SPECIFICATIONS",
        'dimensions': "STRUCTURAL MEASURES",
        'material': "MATERIAL",
        'thickness': "THICKNESS (cm)",
        'contact': "CONTACT",
        'calc': "START ANALYSIS",
        'result_u': "U COEFFICIENT",
        'result_c': "REQUIRED THRESHOLD",
        'compliant': "STATUS: COMPLIANT",
        'non_compliant': "STATUS: NON COMPLIANT",
        'map_title': "SATELLITE SURVEILLANCE"
    }
}
L = texts[st.session_state.lang]

# --- تصميم الواجهة CSS التقني العصري ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Roboto+Mono:wght@400;700&display=swap');
    
    .stApp {{
        background-color: #062016; /* أخضر غامق جداً وفخم */
    }}

    /* العنوان الرئيسي - تصميم مودرن */
    .hero-section {{
        background: rgba(255, 255, 255, 0.03);
        border-left: 10px solid #d21034;
        border-right: 10px solid #006233;
        padding: 40px;
        text-align: center;
        margin-bottom: 30px;
        backdrop-filter: blur(10px);
    }}
    .hero-section h1 {{ 
        color: #ffffff !important; 
        font-family: 'Orbitron', sans-serif;
        font-size: 32px;
        margin: 0;
    }}
    .hero-section p {{ 
        color: #00ff88 !important; 
        font-family: 'Roboto Mono', monospace;
        letter-spacing: 2px;
        margin-top: 10px;
    }}

    /* إطارات الخريطة والبطاقات - No White Frames */
    .modern-card {{
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 20px;
        border-radius: 2px;
        box-shadow: 10px 10px 0px rgba(0,0,0,0.3);
    }}

    .map-frame {{
        border: 2px solid #ffffff;
        padding: 5px;
        background: #000;
        box-shadow: 0 0 30px rgba(0, 255, 136, 0.2);
    }}

    /* أزرار اللغات */
    .lang-btn-group {{
        display: flex;
        justify-content: center;
        gap: 15px;
        margin-bottom: 20px;
    }}
    
    .stButton>button {{
        background: transparent !important;
        color: #ffffff !important;
        border: 1px solid #d21034 !important;
        font-family: 'Orbitron', sans-serif !important;
        font-weight: bold !important;
        transition: 0.3s ease;
    }}
    .stButton>button:hover {{
        background: #d21034 !important;
        box-shadow: 0 0 15px #d21034;
    }}

    /* تعديلات الحقول */
    label {{ color: #00ff88 !important; font-size: 12px !important; text-transform: uppercase; }}
    input, select {{ background: #0a2a1d !important; color: white !important; border: 1px solid #006233 !important; }}
    </style>
""", unsafe_allow_html=True)

# --- بار اللغات العلوي ---
st.markdown('<div class="lang-btn-group">', unsafe_allow_html=True)
col_l1, col_l2, col_l3, col_l4, col_l5 = st.columns([2,1,1,1,2])
with col_l2: st.button("AR", on_click=set_lang, args=('ar',), use_container_width=True)
with col_l3: st.button("FR", on_click=set_lang, args=('fr',), use_container_width=True)
with col_l4: st.button("EN", on_click=set_lang, args=('en',), use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# --- قسم العنوان ---
st.markdown(f"""
    <div class="hero-section">
        <h1>{L['main_title']}</h1>
        <p>{L['sub_title']}</p>
    </div>
""", unsafe_allow_html=True)

# --- التخطيط الرئيسي ---
col_map, col_form = st.columns([1.6, 1], gap="large")

with col_form:
    st.markdown(f"#### {L['location']}")
    with st.container():
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang=='ar' else 'name']}" for w in wilayas_list]
            sel_w = st.selectbox("SYSTEM_CORE_ID", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w)
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.code(f"LAT: {lat} | LON: {lon} | ZONE: {zone}", language="python")

    st.markdown(f"#### {L['parois']}")
    with st.container():
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            rsi_rse = st.selectbox(L['contact'], [0.17, 0.22], format_func=lambda x: "EXTERNAL_SCAN (0.17)" if x==0.17 else "INTERNAL_SCAN (0.22)")

    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        target_c = 1.2
        if verification_data and 'c_parois_verticales' in verification_data:
            ref = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref.get(zone, 1.2)
        
        st.divider()
        is_ok = u_val <= target_c
        final_color = "#00ff88" if is_ok else "#ff3333"
        
        st.metric(L['result_u'], f"{u_val:.4f}")
        st.metric(L['result_c'], f"{target_c}")
        st.markdown(f"""
            <div style="border: 2px solid {final_color}; padding: 20px; text-align: center; color: {final_color}; font-weight: bold; background: rgba(0,0,0,0.3);">
                {L['compliant'] if is_ok else L['non_compliant']}
            </div>
        """, unsafe_allow_html=True)

with col_map:
    st.markdown(f"#### {L['map_title']}")
    st.markdown('<div class="map-frame">', unsafe_allow_html=True)
    m = folium.Map(location=[lat, lon], zoom_start=15, 
                   tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}', 
                   attr='Google Satellite Hybrid')
    folium.CircleMarker([lat, lon], radius=15, color="#d21034", weight=5, fill=True, fill_color="#00ff88").add_to(m)
    folium_static(m, width=820, height=560)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['dimensions']}")
    with st.container():
        d1, d2 = st.columns(2)
        d1.number_input("H_VAL (m)", 1.0, 50.0, 3.0)
        d2.number_input("W_VAL (m)", 1.0, 150.0, 10.0)
