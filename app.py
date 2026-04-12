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
        'main_title': "نظام التحليل الحراري للمباني",
        'sub_title': "وحدة المطابقة التقنية DTR C 3.2/4",
        'location': "البيانات الجغرافية",
        'parois': "مواصفات الغلاف",
        'dimensions': "القياسات الهيكلية",
        'material': "المادة الإنشائية",
        'thickness': "السمك (cm)",
        'contact': "بيئة التلامس",
        'calc': "بدء التحليل التقني",
        'result_u': "معامل U الحالي",
        'result_c': "المعيار المطلوب",
        'compliant': "الحالة: مطابق تقنياً",
        'non_compliant': "الحالة: غير مطابق",
        'map_title': "المسح الفضائي الرقمي"
    },
    'fr': {
        'main_title': "SYSTEME D'ANALYSE THERMIQUE",
        'sub_title': "CONFORMITE REGLEMENTAIRE DTR C 3.2/4",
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
    }
}
L = texts[st.session_state.lang]

# --- تصميم الواجهة التقني المتطور (Technical Light Mode) ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap');
    * {{ font-family: 'JetBrains Mono', monospace; }}
    
    .stApp {{
        background-color: #f8f9fa;
    }}

    /* إطار العنوان - ألوان العلم الوطني */
    .technical-header {{
        background-color: #ffffff;
        border-top: 12px solid #006233;
        border-bottom: 5px solid #d21034;
        border-left: 2px solid #dddddd;
        border-right: 2px solid #dddddd;
        padding: 30px;
        text-align: center;
        margin-bottom: 25px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05);
    }}
    .technical-header h1 {{ color: #1a1a1a !important; font-weight: 800; margin: 0; }}
    .technical-header p {{ color: #006233 !important; font-weight: 700; margin-top: 5px; }}

    /* إطار الخريطة الهندسي */
    .map-frame-wrapper {{
        background-color: #ffffff;
        padding: 8px;
        border: 2px solid #000000;
        border-radius: 4px;
        box-shadow: 10px 10px 0px #006233;
        margin-bottom: 20px;
    }}

    /* أزرار اختيار اللغة */
    .lang-bar {{
        display: flex;
        justify-content: center;
        gap: 10px;
        margin-bottom: 20px;
        padding: 10px;
        background: #eeeeee;
        border-radius: 5px;
    }}
    
    .stButton>button {{
        border-radius: 0px !important;
        font-weight: bold !important;
        text-transform: uppercase;
    }}
    </style>
""", unsafe_allow_html=True)

# --- بار اللغات العلوي ---
lang_col1, lang_col2, lang_col3 = st.columns([2, 1, 2])
with lang_col2:
    st.markdown('<div class="lang-bar">', unsafe_allow_html=True)
    la_col1, la_col2 = st.columns(2)
    la_col1.button("AR", on_click=set_lang, args=('ar',), use_container_width=True)
    la_col2.button("FR", on_click=set_lang, args=('fr',), use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# --- العنوان ---
st.markdown(f"""
    <div class="technical-header">
        <h1>{L['main_title']}</h1>
        <p>{L['sub_title']}</p>
    </div>
""", unsafe_allow_html=True)

# --- التخطيط الرئيسي ---
col_map, col_form = st.columns([1.6, 1], gap="large")

with col_form:
    st.markdown(f"#### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang=='ar' else 'name']}" for w in wilayas_list]
            sel_w = st.selectbox("WILAYA_ID", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w)
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.code(f"COORD: {lat}, {lon}\nZONE: {zone}")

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
        color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{color}; color:white; padding:15px; text-align:center; font-weight:700;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"#### {L['map_title']}")
    st.markdown('<div class="map-frame-wrapper">', unsafe_allow_html=True)
    # خريطة قمر صناعي عالية الدقة
    m = folium.Map(location=[lat, lon], zoom_start=15, 
                   tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}', 
                   attr='Google Satellite Hybrid')
    folium.Marker([lat, lon], icon=folium.Icon(color='red')).add_to(m)
    folium_static(m, width=820, height=560)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['dimensions']}")
    with st.container(border=True):
        d1, d2 = st.columns(2)
        d1.number_input("HEIGHT (m)", 1.0, 50.0, 3.0)
        d2.number_input("WIDTH (m)", 1.0, 150.0, 10.0)
