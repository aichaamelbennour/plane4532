import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- Page Settings ---
st.set_page_config(page_title="DTR Thermal Pro 69", layout="wide")

# --- Data Loading Function ---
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

# --- Language Management ---
if 'lang' not in st.session_state: st.session_state.lang = 'fr'
def set_lang(lang_code): st.session_state.lang = lang_code

texts = {
    'ar': {
        'main_title': "نظام التحليل الطاقي والحراري للمباني",
        'sub_title': "منصة تقنية للمطابقة مع المعيار DTR C 3.2/4 - CNERIB",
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
        'map_title': "تحليل الموقع عبر خرائط جوجل"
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
        'map_title': "ANALYSE DU SITE VIA GOOGLE MAPS"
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
        'map_title': "GOOGLE MAPS SITE ANALYSIS"
    }
}
L = texts[st.session_state.lang]

# --- Technical UI CSS (No Emojis) ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@300;500;700&display=swap');
    * {{ font-family: 'JetBrains Mono', monospace; }}
    
    /* Technical Header Frame */
    .header-box {{
        background: #ffffff;
        border-left: 15px solid #006233;
        border-right: 15px solid #d21034;
        padding: 25px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 4px 0px #eeeeee;
        position: relative;
    }}
    .header-box::before {{
        content: "";
        position: absolute;
        top: 0; left: 0; width: 100%; height: 5px;
        background: linear-gradient(90deg, #006233, #ffffff, #d21034);
    }}
    .header-box h1 {{ color: #1e1e1e !important; font-weight: 700; margin: 0; letter-spacing: 1px; }}
    .header-box p {{ color: #666666 !important; font-weight: 500; margin-top: 5px; }}

    /* Technical Map Frame */
    .map-container {{
        background: #1a1a1a;
        padding: 10px;
        border: 2px solid #333333;
        border-radius: 4px;
        position: relative;
    }}
    .map-container::after {{
        content: "SCANNING_MODE: ACTIVE";
        position: absolute;
        bottom: 15px; right: 25px;
        color: #00ff00; font-size: 10px; font-weight: bold;
        z-index: 1000;
    }}
    
    .stButton>button {{
        background: #1e1e1e !important;
        color: #ffffff !important;
        border: 1px solid #444444 !important;
        border-radius: 2px !important;
        font-weight: bold !important;
        width: 100%;
    }}
    .stButton>button:hover {{
        background: #006233 !important;
        border-color: #00ff00 !important;
    }}
    </style>
    
    <div class="header-box">
        <h1>{L['main_title']}</h1>
        <p>{L['sub_title']}</p>
    </div>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.write("LANGUAGE SELECTION")
    c1, c2, c3 = st.columns(3)
    with c1: st.button("AR", on_click=set_lang, args=('ar',))
    with c2: st.button("FR", on_click=set_lang, args=('fr',))
    with c3: st.button("EN", on_click=set_lang, args=('en',))
    st.divider()
    st.caption("CORE_ENGINE: DTR C 3.2/4")

# --- Layout ---
col_map, col_data = st.columns([1.4, 1], gap="large")

with col_data:
    st.markdown(f"### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang=='ar' else 'name']}" for w in wilayas_list]
            sel_w_name = st.selectbox("WILAYA_ID", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w_name)
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.code(f"ZONE: {zone} | ALT: {curr_w.get('elevation', 0)}m")

    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            rsi_rse = st.selectbox(L['contact'], [0.17, 0.22], 
                                   format_func=lambda x: "EXTERNAL_CONTACT (0.17)" if x==0.17 else "UNHEATED_SPACE (0.22)")

    if st.button(L['calc']):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        target_c = 1.2
        if verification_data and 'c_parois_verticales' in verification_data:
            ref = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref.get(zone, 1.2)
        
        st.divider()
        st.metric(L['result_u'], f"{u_val:.3f} W/m2.K")
        st.metric(L['result_c'], f"{target_c} W/m2.K")
        
        is_ok = u_val <= target_c
        color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{color}; color:white; padding:15px; border-radius:4px; text-align:center; font-weight:bold;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"### {L['map_title']}")
    st.markdown('<div class="map-container">', unsafe_allow_html=True)
    # Google Maps Satellite Hybrid Logic
    m = folium.Map(location=[lat, lon], zoom_start=14, 
                   tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}', 
                   attr='Google Maps Hybrid')
    folium.CircleMarker([lat, lon], radius=10, color="#d21034", fill=True, fill_color="#d21034").add_to(m)
    folium_static(m, width=730, height=520)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"### {L['dimensions']}")
    with st.container(border=True):
        d1, d2 = st.columns(2)
        d1.number_input("HEIGHT (m)", 1.0, 100.0, 3.0, key="h_val")
        d2.number_input("WIDTH (m)", 1.0, 200.0, 10.0, key="w_val")
