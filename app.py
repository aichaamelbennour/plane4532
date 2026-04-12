import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro 69", page_icon="🇩🇿", layout="wide")

# --- دالة تحميل البيانات ودمج المناطق ---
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
    # دمج المناطق من الملفات المرفوعة (A, A1, B, C)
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
        'sub_title': "منصة تقنية للمطابقة مع المعيار DTR C 3.2/4 - CNERIB",
        'location': "البيانات المناخية والجغرافية",
        'parois': "المواصفات التقنية للغلاف",
        'dimensions': "أبعاد الهيكل الإنشائي",
        'material': "المادة الإنشائية",
        'thickness': "السمك الإنشائي (cm)",
        'contact': "بيئة التلامس",
        'calc': "بدء المعالجة التقنية",
        'result_u': "معامل الانتقال الحراري (U)",
        'result_c': "العتبة المرجعية (c)",
        'compliant': "مطابق للمعايير التقنية ✅",
        'non_compliant': "غير مطابق - يتطلب عزل إضافي ❌",
        'map_title': "المسح الفضائي للموقع"
    },
    'fr': {
        'main_title': "Système d'Analyse Thermique et Énergétique",
        'sub_title': "Plateforme de Conformité Réglementaire DTR C 3.2/4",
        'location': "Données Climatiques & Géographiques",
        'parois': "Spécifications de l'Enveloppe",
        'dimensions': "Dimensions de la Structure",
        'material': "Matériau de Construction",
        'thickness': "Épaisseur (cm)",
        'contact': "Environnement de Contact",
        'calc': "Lancer le Traitement",
        'result_u': "Coefficient de Transfert (U)",
        'result_c': "Seuil de Référence (c)",
        'compliant': "Conforme aux Normes ✅",
        'non_compliant': "Non Conforme - Isolation Requise ❌",
        'map_title': "Scan Satellite du Site"
    },
    'en': {
        'main_title': "Building Thermal & Energy Analysis System",
        'sub_title': "Technical Compliance Platform for DTR C 3.2/4 Standards",
        'location': "Climate & Geographical Data",
        'parois': "Envelope Technical Specifications",
        'dimensions': "Structure Dimensions",
        'material': "Construction Material",
        'thickness': "Thickness (cm)",
        'contact': "Contact Environment",
        'calc': "Execute Technical Processing",
        'result_u': "Transfer Coefficient (U)",
        'result_c': "Reference Threshold (c)",
        'compliant': "Technically Compliant ✅",
        'non_compliant': "Non-Compliant - Reinforcement Needed ❌",
        'map_title': "Site Satellite Analysis"
    }
}
L = texts[st.session_state.lang]

# --- التصميم البصري (أخضر، أحمر، أبيض) ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;500;700&display=swap');
    * {{ font-family: 'Roboto', sans-serif; }}
    
    .header-box {{
        background: linear-gradient(90deg, #006233 0%, #008542 45%, #ffffff 50%, #d21034 55%, #a60d29 100%);
        padding: 35px; border-radius: 0 0 25px 25px; text-align: center;
        box-shadow: 0 8px 25px rgba(0,0,0,0.15); margin-bottom: 25px;
    }}
    .header-box h1 {{ color: #ffffff !important; font-weight: 700; margin: 0; }}
    .header-box p {{ color: #ffffff !important; opacity: 0.9; font-weight: 300; }}

    .map-frame {{
        border: 4px solid #ffffff; border-radius: 20px; overflow: hidden;
        box-shadow: 0 12px 30px rgba(0,0,0,0.2);
    }}
    
    .stButton>button {{
        background: linear-gradient(90deg, #006233, #d21034) !important;
        color: white !important; border-radius: 12px !important; font-weight: bold !important;
    }}
    </style>
    <div class="header-box">
        <h1>{L['main_title']}</h1>
        <p>{L['sub_title']}</p>
    </div>
""", unsafe_allow_html=True)

# --- القائمة الجانبية للغات ---
with st.sidebar:
    st.write("🌍 Selection de la Langue / Language Selection")
    c1, c2, c3 = st.columns(3)
    with c1: st.button("AR", on_click=set_lang, args=('ar',), use_container_width=True)
    with c2: st.button("FR", on_click=set_lang, args=('fr',), use_container_width=True)
    with c3: st.button("EN", on_click=set_lang, args=('en',), use_container_width=True)
    st.divider()
    st.caption("DTR C 3.2/4 - Technical Edition")

# --- التخطيط الرئيسي ---
col_left, col_right = st.columns([1.3, 1], gap="large")

with col_right:
    st.markdown(f"### 📍 {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang=='ar' else 'name']}" for w in wilayas_list]
            sel_w_name = st.selectbox("Wilaya Identification", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w_name)
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.info(f"Analyzed Zone: **{zone}** | Elevation: **{curr_w.get('elevation', 0)}m**")

    st.markdown(f"### 🔬 {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            rsi_rse = st.selectbox(L['contact'], [0.17, 0.22], 
                                   format_func=lambda x: "Contact Extérieur (0.17)" if x==0.17 else "Local Non Chauffé (0.22)")

    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        target_c = 1.2
        if verification_data and 'c_parois_verticales' in verification_data:
            ref = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref.get(zone, 1.2)
        
        st.divider()
        st.metric(L['result_u'], f"{u_val:.3f} W/m².K")
        st.metric(L['result_c'], f"{target_c} W/m².K")
        
        is_ok = u_val <= target_c
        color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{color}; color:white; padding:20px; border-radius:15px; text-align:center; font-size:20px; font-weight:bold;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_left:
    st.markdown(f"### 🛰️ {L['map_title']}")
    st.markdown('<div class="map-frame">', unsafe_allow_html=True)
    m = folium.Map(location=[lat, lon], zoom_start=11, 
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', 
                   attr='Esri Satellite')
    folium.Marker([lat, lon], popup=f"{curr_w['name']} Zone {zone}", icon=folium.Icon(color='red')).add_to(m)
    folium_static(m, width=750, height=520)
    st.markdown('</div>', unsafe_allow_html=True)

    # --- إضافة أبعاد المبنى هنا ---
    st.markdown(f"### 📏 {L['dimensions']}")
    with st.container(border=True):
        d_col1, d_col2 = st.columns(2)
        with d_col1:
            st.number_input("Hauteur / Height (m)", 1.0, 100.0, 3.0, key="h_dim")
        with d_col2:
            st.number_input("Largeur / Width (m)", 1.0, 200.0, 10.0, key="w_dim")
