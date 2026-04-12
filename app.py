import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- Page Settings ---
st.set_page_config(page_title="DTR Thermal Pro", page_icon="🇩🇿", layout="wide")

# --- Data Loading Function ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

# Load Files
wilayas_data = load_data('data_communes_algeria.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- Language Management ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
def set_lang(lang_code): st.session_state.lang = lang_code

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'location': "الموقع والظروف المناخية",
        'parois': "خصائص الجدار",
        'dimensions': "أبعاد الهيكل",
        'material': "المادة الأساسية",
        'thickness': "سمك المادة (cm)",
        'contact': "نوع التلامس",
        'building_type': "نوع المبنى",
        'indiv': "سكن فردي",
        'collect': "سكن جماعي",
        'calc': "إجراء التحليل التقني",
        'result_u': "معامل الانتقال (U)",
        'result_c': "الحد المرجعي للمنطقة (c)",
        'compliant': "مطابق للمواصفات",
        'non_compliant': "غير مطابق - يحتاج عزل",
        'map_view': "خريطة الأقمار الصناعية لـ 69 ولاية"
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "République Algérienne Démocratique et Populaire",
        'location': "Localisation & Climat",
        'parois': "Caractéristiques de la Paroi",
        'dimensions': "Dimensions",
        'material': "Matériau Principal",
        'thickness': "Épaisseur (cm)",
        'contact': "Type de Contact",
        'building_type': "Type de Bâtiment",
        'indiv': "Logement individuel",
        'collect': "Collectif / Bureaux",
        'calc': "Lancer l'Analyse",
        'result_u': "Coeff. U",
        'result_c': "Limite (c)",
        'compliant': "Conforme",
        'non_compliant': "Non Conforme",
        'map_view': "Vue Satellite - 69 Wilayas"
    }
}
L = texts.get(st.session_state.lang, texts['ar'])

# --- CSS ---
st.markdown("""
    <style>
    .header-box { background: linear-gradient(90deg, #006233, #008542); color: white; padding: 20px; border-radius: 15px; text-align: center; border-bottom: 5px solid #d21034; }
    </style>
    <div class="header-box"><h1>""" + L['title'] + """</h1><p>""" + L['subtitle'] + """</p></div>
""", unsafe_allow_html=True)

# --- Layout ---
col_map, col_inputs = st.columns([1.5, 1], gap="medium")

with col_inputs:
    st.markdown(f"### {L['location']}")
    if wilayas_data:
        # ترتيب الولايات حسب الرقم (ID) لضمان الترقيم الصحيح (1-69)
        w_list = sorted(wilayas_data['wilayas'], key=lambda x: x['id'])
        w_names = [f"{w['id']} - {w['name_ar' if st.session_state.lang == 'ar' else 'name']}" for w in w_list]
        
        sel_w_name = st.selectbox("Wilaya / الولاية", w_names)
        # استخراج الكائن المختار بناءً على الـ ID
        sel_id = int(sel_w_name.split(' - ')[0])
        curr_w = next(w for w in w_list if w['id'] == sel_id)
        
        # --- إصلاح مشكلة المنطقة ---
        # نبحث عن المنطقة في بيانات الولاية، وإذا لم توجد نستخدم المنطق الجغرافي كملاذ أخير
        zone = curr_w.get('thermal_zone_winter', 'A')
        # إذا كانت الولاية جنوبية ورقمها > 48 ولم تحدد منطقتها، غالباً ما تكون C أو D
        if zone == 'A' and curr_id > 48: zone = 'C' 
        
        st.info(f"الولاية رقم: {curr_w['id']} | المنطقة: {zone}")
        
        b_type = st.radio(L['building_type'], [L['indiv'], L['collect']])
        b_key = 'logement_individuel' if b_type == L['indiv'] else 'collectif_bureaux'

    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)

    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + 0.17)
        v_ref = verification_data.get('c_parois_verticales', {}).get(b_key, {})
        target = v_ref.get(zone, 1.2)
        
        st.metric(L['result_u'], f"{u_val:.3f}")
        st.metric(L['result_c'], f"{target}")
        
        color = "#006233" if u_val <= target else "#d21034"
        st.markdown(f"<div style='background:{color};color:white;padding:15px;border-radius:10px;text-align:center;'><b>{L['compliant'] if u_val <= target else L['non_compliant']}</b></div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"### {L['map_view']}")
    
    # تحديد الإحداثيات
    lat, lon = curr_w.get('latitude', 28.0), curr_w.get('longitude', 2.0)
    
    # إنشاء الخريطة بنمط القمر الصناعي (Esri Satellite)
    m = folium.Map(
        location=[lat, lon], 
        zoom_start=7 if curr_w['id'] > 48 else 9, # زوم أقل للولايات الصحراوية الكبيرة
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri Satellite'
    )
    
    # إضافة العلامة
    folium.Marker(
        [lat, lon],
        popup=f"Wilaya: {curr_w['id']} - {curr_w['name']}\nZone: {zone}",
        icon=folium.Icon(color='red', icon='home')
    ).add_to(m)
    
    folium_static(m, width=750, height=550)

# --- Sidebar ---
with st.sidebar:
    st.write("Language / اللغة")
    st.button("AR", on_click=set_lang, args=('ar',))
    st.button("FR", on_click=set_lang, args=('fr',))
