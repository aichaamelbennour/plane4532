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

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'fr'
def set_lang(lang_code): st.session_state.lang = lang_code

texts = {
    'ar': {
        'main_title': "نظام التحليل الطاقي والحراري للمباني",
        'sub_title': "وحدة معالجة المطابقة التنظيمية DTR C 3.2/4 - الجزائر",
        'location': "المعطيات الجغرافية والمناخية",
        'parois': "خصائص الغلاف الحراري للمنشأة",
        'dimensions': "القياسات الهيكلية للمبنى",
        'material': "المادة الانشائية",
        'thickness': "السمك التقني (cm)",
        'contact': "محيط التلامس",
        'calc': "تنفيذ المعالجة الحسابية",
        'result_u': "معامل الانتقال الحراري الحالي (U)",
        'result_c': "العتبة المرجعية المطلوبة (c)",
        'compliant': "حالة المطابقة: مطابق للمعايير",
        'non_compliant': "حالة المطابقة: غير مطابق - يتطلب عزل",
        'map_title': "المسح الفضائي لموقع المنشأة"
    },
    'fr': {
        'main_title': "SYSTEME D'ANALYSE THERMIQUE ET ENERGETIQUE",
        'sub_title': "UNITE DE CONFORMITE REGLEMENTAIRE DTR C 3.2/4 - ALGERIE",
        'location': "DONNEES GEOGRAPHIQUES ET CLIMATIQUES",
        'parois': "CARACTERISTIQUES DE L'ENVELOPPE THERMIQUE",
        'dimensions': "DIMENSIONS STRUCTURELLES DU BATIMENT",
        'material': "MATERIAU DE CONSTRUCTION",
        'thickness': "EPAISSEUR TECHNIQUE (cm)",
        'contact': "ENVIRONNEMENT DE CONTACT",
        'calc': "EXECUTER LE TRAITEMENT CALCULATOIRE",
        'result_u': "COEFFICIENT DE TRANSFERT ACTUEL (U)",
        'result_c': "SEUIL DE REFERENCE REQUIS (c)",
        'compliant': "STATUT: CONFORME AUX NORMES",
        'non_compliant': "STATUT: NON CONFORME - ISOLATION REQUISE",
        'map_title': "SURVEILLANCE SATELLITAIRE DU SITE"
    },
    'en': {
        'main_title': "BUILDING THERMAL AND ENERGY ANALYSIS SYSTEM",
        'sub_title': "REGULATORY COMPLIANCE UNIT DTR C 3.2/4 - ALGERIA",
        'location': "GEOGRAPHICAL AND CLIMATIC DATA",
        'parois': "THERMAL ENVELOPE CHARACTERISTICS",
        'dimensions': "BUILDING STRUCTURAL DIMENSIONS",
        'material': "CONSTRUCTION MATERIAL",
        'thickness': "TECHNICAL THICKNESS (cm)",
        'contact': "CONTACT ENVIRONMENT",
        'calc': "EXECUTE CALCULATIVE PROCESSING",
        'result_u': "CURRENT TRANSFER COEFFICIENT (U)",
        'result_c': "REQUIRED REFERENCE THRESHOLD (c)",
        'compliant': "STATUS: COMPLIANT WITH STANDARDS",
        'non_compliant': "STATUS: NON-COMPLIANT - ISOLATION NEEDED",
        'map_title': "SATELLITE SITE SURVEILLANCE"
    }
}
L = texts[st.session_state.lang]

# --- تصميم الواجهة CSS (ألوان وطنية + نمط معماري) ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap');
    * {{ font-family: 'JetBrains Mono', monospace; }}
    
    /* تصميم إطار العنوان الجديد */
    .main-header {{
        background-color: #ffffff;
        border-top: 10px solid #006233;
        border-left: 10px solid #006233;
        border-right: 10px solid #d21034;
        border-bottom: 2px solid #eeeeee;
        padding: 30px;
        text-align: center;
        margin-bottom: 40px;
    }}
    .main-header h1 {{ color: #1a1a1a !important; font-weight: 800; margin: 0; letter-spacing: -0.5px; }}
    .main-header p {{ color: #006233 !important; font-weight: 700; margin-top: 10px; }}

    /* إطار الخريطة التقني */
    .satellite-frame {{
        border: 1px solid #000000;
        padding: 4px;
        background-color: #ffffff;
        box-shadow: 8px 8px 0px #d21034;
        margin-bottom: 20px;
    }}

    /* تصميم الأزرار */
    .stButton>button {{
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        border-radius: 0px !important;
        border: 1px solid #1a1a1a !important;
        font-weight: 700 !important;
        transition: 0.3s;
    }}
    .stButton>button:hover {{
        background-color: #006233 !important;
        border-color: #006233 !important;
    }}
    </style>
    
    <div class="main-header">
        <h1>{L['main_title']}</h1>
        <p>{L['sub_title']}</p>
    </div>
""", unsafe_allow_html=True)

# --- القائمة الجانبية ---
with st.sidebar:
    st.write("SYSTEM_LANGUAGE_MODULE")
    st.button("ARABIC_LANG", on_click=set_lang, args=('ar',), use_container_width=True)
    st.button("FRENCH_LANG", on_click=set_lang, args=('fr',), use_container_width=True)
    st.button("ENGLISH_LANG", on_click=set_lang, args=('en',), use_container_width=True)
    st.divider()
    st.caption("DTR ENGINE V2.1.0")

# --- التخطيط الرئيسي ---
col_map, col_data = st.columns([1.5, 1], gap="large")

with col_data:
    st.markdown(f"#### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang=='ar' else 'name']}" for w in wilayas_list]
            sel_w = st.selectbox("IDENTIFICATION_WILAYA", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w)
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.code(f"LOC: {lat}, {lon}\nZONE_THERMIQUE: {zone}\nALTITUDE: {curr_w.get('elevation', 0)}m")

    st.markdown(f"#### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            rsi_rse = st.selectbox(L['contact'], [0.17, 0.22], format_func=lambda x: "EXTERIEUR (0.17)" if x==0.17 else "INTERIEUR (0.22)")

    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        target_c = 1.2
        if verification_data and 'c_parois_verticales' in verification_data:
            ref = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref.get(zone, 1.2)
        
        st.divider()
        st.metric(L['result_u'], f"{u_val:.4f} W/m2.K")
        st.metric(L['result_c'], f"{target_c} W/m2.K")
        
        is_ok = u_val <= target_c
        color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{color}; color:white; padding:15px; text-align:center; font-weight:700;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"#### {L['map_title']}")
    st.markdown('<div class="satellite-frame">', unsafe_allow_html=True)
    # استخدام خرائط الأقمار الصناعية عالية الدقة (Satellite Hybrid) من Google
    m = folium.Map(location=[lat, lon], zoom_start=15, 
                   tiles='https://mt1.google.com/vt/lyrs=s,h&x={x}&y={y}&z={z}', 
                   attr='Google Satellite Hybrid')
    folium.CircleMarker([lat, lon], radius=10, color="#d21034", fill=True, fill_color="#d21034").add_to(m)
    folium_static(m, width=780, height=540)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['dimensions']}")
    with st.container(border=True):
        d1, d2 = st.columns(2)
        d1.number_input("H_METERS (m)", 1.0, 100.0, 3.0)
        d2.number_input("W_METERS (m)", 1.0, 200.0, 10.0)
