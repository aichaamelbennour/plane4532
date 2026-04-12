import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- Page Settings ---
st.set_page_config(page_title="DTR Thermal Pro 69", layout="wide")

# --- Data Loading ---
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

# --- Language Setup ---
if 'lang' not in st.session_state: st.session_state.lang = 'fr'
def set_lang(lang_code): st.session_state.lang = lang_code

texts = {
    'ar': {
        'main_title': "نظام التحليل الطاقي والحراري للمباني",
        'sub_title': "المنصة التقنية للمطابقة التنظيمية DTR C 3.2/4",
        'location': "البيانات المناخية والجغرافية",
        'parois': "المواصفات التقنية للغلاف",
        'dimensions': "ابعاد الهيكل الانشائي",
        'material': "المادة الانشائية",
        'thickness': "السمك الانشائي (cm)",
        'contact': "بيئة التلامس",
        'calc': "بدء المعالجة التقنية",
        'result_u': "معامل الانتقال الحراري (U)",
        'result_c': "العتبة المرجعية (c)",
        'compliant': "مطابق للمعايير التقنية",
        'non_compliant': "غير مطابق - يتطلب عزل اضافي",
        'map_title': "التحليل الطبوغرافي والارتفاعات"
    },
    'fr': {
        'main_title': "SYSTEME D'ANALYSE THERMIQUE ET ENERGETIQUE",
        'sub_title': "PLATEFORME DE CONFORMITE REGLEMENTAIRE DTR C 3.2/4",
        'location': "DONNEES CLIMATIQUES ET GEOGRAPHIQUES",
        'parois': "SPECIFICATIONS DE L'ENVELOPPE",
        'dimensions': "DIMENSIONS DE LA STRUCTURE",
        'material': "MATERIAU DE CONSTRUCTION",
        'thickness': "EPAISSEUR (cm)",
        'contact': "ENVIRONNEMENT DE CONTACT",
        'calc': "LANCER LE TRAITEMENT",
        'result_u': "COEFFICIENT DE TRANSFERT (U)",
        'result_c': "SEUIL DE REFERENCE (c)",
        'compliant': "CONFORME AUX NORMES",
        'non_compliant': "NON CONFORME - ISOLATION REQUISE",
        'map_title': "ANALYSE TOPOGRAPHIQUE ET ALTITUDE"
    },
    'en': {
        'main_title': "BUILDING THERMAL AND ENERGY ANALYSIS SYSTEM",
        'sub_title': "TECHNICAL COMPLIANCE PLATFORM DTR C 3.2/4",
        'location': "CLIMATE AND GEOGRAPHICAL DATA",
        'parois': "ENVELOPE TECHNICAL SPECIFICATIONS",
        'dimensions': "STRUCTURE DIMENSIONS",
        'material': "CONSTRUCTION MATERIAL",
        'thickness': "THICKNESS (cm)",
        'contact': "CONTACT ENVIRONMENT",
        'calc': "EXECUTE TECHNICAL PROCESSING",
        'result_u': "TRANSFER COEFFICIENT (U)",
        'result_c': "REFERENCE THRESHOLD (c)",
        'compliant': "TECHNICALLY COMPLIANT",
        'non_compliant': "NON-COMPLIANT - REINFORCEMENT NEEDED",
        'map_title': "TOPOGRAPHIC AND ELEVATION ANALYSIS"
    }
}
L = texts[st.session_state.lang]

# --- Technical & National UI Design ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@400;700&display=swap');
    * {{ font-family: 'Roboto Mono', monospace; }}
    
    /* Technical Header with National Colors */
    .header-container {{
        border-top: 8px solid #006233;
        border-bottom: 8px solid #d21034;
        background-color: #ffffff;
        padding: 30px;
        text-align: center;
        margin-bottom: 40px;
        box-shadow: 0 10px 20px rgba(0,0,0,0.05);
    }}
    .header-container h1 {{ color: #1a1a1a !important; font-weight: 700; letter-spacing: -1px; margin: 0; }}
    .header-container p {{ color: #444444 !important; font-weight: 400; margin-top: 10px; }}

    /* Grid Layout for Forms */
    .stCodeBlock {{ background-color: #f1f3f4 !important; }}
    
    /* Technical Map Frame */
    .map-technical-frame {{
        border: 2px solid #1a1a1a;
        padding: 5px;
        background-color: #ffffff;
        box-shadow: 10px 10px 0px #006233;
        margin-bottom: 20px;
    }}
    
    /* Technical Button */
    .stButton>button {{
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 0px !important;
        font-weight: 700 !important;
        height: 50px;
        transition: 0.2s;
    }}
    .stButton>button:hover {{
        background-color: #d21034 !important;
    }}
    </style>
    
    <div class="header-container">
        <h1>{L['main_title']}</h1>
        <p>{L['sub_title']}</p>
    </div>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.write("SYSTEM_LANGUAGE")
    st.button("ARABIC", on_click=set_lang, args=('ar',), use_container_width=True)
    st.button("FRENCH", on_click=set_lang, args=('fr',), use_container_width=True)
    st.button("ENGLISH", on_click=set_lang, args=('en',), use_container_width=True)
    st.divider()
    st.caption("VERSION: 2.0.4-BETA")

# --- Layout ---
col_map, col_form = st.columns([1.4, 1], gap="large")

with col_form:
    st.markdown(f"#### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang=='ar' else 'name']}" for w in wilayas_list]
            sel_w = st.selectbox("WILAYA_SELECTOR", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w)
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.code(f"COORD: {lat}, {lon}\nZONE: {zone}\nELEV: {curr_w.get('elevation', 0)}m")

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
        st.metric(L['result_u'], f"{u_val:.4f}")
        st.metric(L['result_c'], f"{target_c}")
        
        is_ok = u_val <= target_c
        bg_color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{bg_color}; color:white; padding:15px; text-align:center; font-weight:700;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"#### {L['map_title']}")
    st.markdown('<div class="map-technical-frame">', unsafe_allow_html=True)
    # استخدام خريطة جوجل التضاريسية (Terrain) لإظهار الارتفاعات بشكل تقني
    m = folium.Map(location=[lat, lon], zoom_start=12, 
                   tiles='https://mt1.google.com/vt/lyrs=t,h&x={x}&y={y}&z={z}', 
                   attr='Google Terrain')
    folium.CircleMarker([lat, lon], radius=12, color="#d21034", fill=True, fill_color="#d21034").add_to(m)
    folium_static(m, width=730, height=540)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['dimensions']}")
    with st.container(border=True):
        d1, d2 = st.columns(2)
        d1.number_input("HEIGHT_H (m)", 1.0, 50.0, 3.0)
        d2.number_input("WIDTH_W (m)", 1.0, 150.0, 10.0)
