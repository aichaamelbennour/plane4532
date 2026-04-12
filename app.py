import streamlit as st
import json
import os
from streamlit_folium import folium_static
import folium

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
        'subtitle': "المركز الوطني للدراسات والأبحاث المتكاملة للبناء - CNERIB",
        'location': "الموقع والظروف المناخية",
        'map_title': "خريطة التقسيم الإداري (69 ولاية)",
        'parois': "خصائص الجدار",
        'building_type': "نوع المبنى",
        'indiv': "سكن فردي",
        'collect': "سكن جماعي",
        'calc': "إجراء التحليل التقني",
        'result_u': "معامل الانتقال (U)",
        'result_c': "الحد المرجعي (c)",
        'compliant': "مطابق للمواصفات",
        'non_compliant': "غير مطابق - يحتاج عزل",
        'details': "تفاصيل المنطقة والحساب"
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "Centre National d'Etudes et de Recherches Intégrées du Bâtiment",
        'location': "Localisation & Climat",
        'map_title': "Carte Administrative (69 Wilayas)",
        'parois': "Caractéristiques de la Paroi",
        'building_type': "Type de Bâtiment",
        'indiv': "Logement individuel",
        'collect': "Logement collectif",
        'calc': "Lancer l'Analyse",
        'result_u': "Coeff. U",
        'result_c': "Limite (c)",
        'compliant': "Conforme",
        'non_compliant': "Non Conforme",
        'details': "Détails techniques"
    },
    'en': {
        'title': "Thermal Analyzer (DTR C 3.2/4)",
        'subtitle': "National Center for Integrated Building Studies - CNERIB",
        'location': "Location & Climate",
        'map_title': "Administrative Map (69 Wilayas)",
        'parois': "Wall Characteristics",
        'building_type': "Building Type",
        'indiv': "Individual Housing",
        'collect': "Collective Housing",
        'calc': "Calculate",
        'result_u': "U-Value",
        'result_c': "Limit (c)",
        'compliant': "Compliant",
        'non_compliant': "Non-Compliant",
        'details': "Calculation Details"
    }
}
L = texts[st.session_state.lang]

# --- UI Header ---
st.markdown(f"""
    <div style="background: linear-gradient(90deg, #006233, #008542); color: white; padding: 20px; border-radius: 15px; text-align: center; border-bottom: 5px solid #d21034; margin-bottom: 20px;">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.write("Language / اللغة")
    c1, c2, c3 = st.columns(3)
    with c1: st.button("AR", on_click=set_lang, args=('ar',))
    with c2: st.button("FR", on_click=set_lang, args=('fr',))
    with c3: st.button("EN", on_click=set_lang, args=('en',))
    st.divider()
    st.caption("DTR C 3.2/4 Edition 2016")

# --- Layout ---
col_map, col_inputs = st.columns([1.2, 1], gap="large")

with col_inputs:
    st.markdown(f"### {L['location']}")
    if wilayas_data:
        w_list = wilayas_data['wilayas']
        w_names = [w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in w_list]
        selected_name = st.selectbox("Wilaya", w_names)
        
        # استخراج بيانات الولاية المختارة بدقة
        curr_w = next(w for w in w_list if (w['name_ar' if st.session_state.lang == 'ar' else 'name']) == selected_name)
        
        # تصحيح مشكلة المنطقة: البحث عن المفتاح الصحيح في ملف البيانات
        zone = curr_w.get('thermal_zone_winter', 'A') 
        alt = curr_w.get('elevation', 0)
        
        st.success(f"المنطقة الحرارية: {zone} | الارتفاع: {alt}m")
        
        b_type = st.radio(L['building_type'], [L['indiv'], L['collect']])
        b_key = 'logement_individuel' if b_type == L['indiv'] else 'collectif_bureaux'

    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox("Material", m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input("Thickness (cm)", 1.0, 100.0, 20.0)
            rsi_rse = 0.17 # الافتراضي للتلامس الخارجي

    if st.button(L['calc'], use_container_width=True):
        u_calc = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        
        # جلب الحد المرجعي من ملف التحقق بناء على المنطقة الفعلية
        target_c = 1.2
        if verification_data:
            v_ref = verification_data.get('c_parois_verticales', {}).get(b_key, {})
            target_c = v_ref.get(zone, v_ref.get(zone[0], 1.2))

        st.metric(L['result_u'], f"{u_calc:.3f}")
        st.metric(L['result_c'], f"{target_c}")
        
        is_ok = u_calc <= target_c
        color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{color}; color:white; padding:20px; text-align:center; border-radius:10px; font-weight:bold;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"### {L['map_title']}")
    # إنشاء خريطة مركزة على الجزائر
    m = folium.Map(location=[28.0339, 1.6596], zoom_start=5, control_scale=True)
    
    # إضافة علامة للولاية المختارة
    if 'latitude' in curr_w and 'longitude' in curr_w:
        folium.Marker(
            [curr_w['latitude'], curr_w['longitude']],
            popup=f"{selected_name} (Zone {zone})",
            icon=folium.Icon(color='green' if zone == 'A' else 'orange', icon='info-sign')
        ).add_to(m)
        
        # تحريك الخريطة تلقائياً للولاية المختارة
        m.location = [curr_w['latitude'], curr_w['longitude']]
    
    folium_static(m, width=600, height=500)
