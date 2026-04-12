import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- Page Settings ---
st.set_page_config(page_title="DTR Thermal Pro", layout="wide")

# --- Data Loading ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

wilayas_data = load_data('data_communes_algeria.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- Language ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
L = {
    'ar': {'title': "المحلل الحراري DTR", 'map': "خريطة الجزائر (69 ولاية)", 'calc': "تحليل"},
    'fr': {'title': "Analyseur DTR", 'map': "Carte d'Algérie (69 Wilayas)", 'calc': "Analyser"},
    'en': {'title': "DTR Analyzer", 'map': "Algeria Map (69 Wilayas)", 'calc': "Analyze"}
}[st.session_state.lang]

# --- UI ---
st.title(L['title'])

col_map, col_inputs = st.columns([1.5, 1])

with col_inputs:
    if wilayas_data:
        # ترتيب الولايات حسب الاسم لسهولة البحث
        w_list = sorted(wilayas_data['wilayas'], key=lambda x: x['name_ar' if st.session_state.lang == 'ar' else 'name'])
        w_names = [w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in w_list]
        
        selected_name = st.selectbox("Wilaya / الولاية", w_names)
        curr_w = next(w for w in w_list if (w['name_ar' if st.session_state.lang == 'ar' else 'name']) == selected_name)
        
        # استخراج المنطقة المناخية - التأكد من وجود المفتاح
        zone = curr_w.get('thermal_zone_winter', 'A')
        st.info(f"Zone: {zone} | Elevation: {curr_w.get('elevation', 0)}m")
        
        # اختيار المادة
        m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
        sel_m = st.selectbox("Material", m_names)
        curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
        thick = st.number_input("Thickness (cm)", 1.0, 100.0, 20.0)

    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + 0.17)
        # جلب الحد من DTR
        v_ref = verification_data.get('c_parois_verticales', {}).get('logement_individuel', {})
        target = v_ref.get(zone, 1.2)
        
        st.metric("U-Value", f"{u_val:.3f}")
        st.metric("Limit", f"{target}")
        if u_val <= target:
            st.success("Conforme / مطابق")
        else:
            st.error("Non Conforme / غير مطابق")

with col_map:
    st.subheader(L['map'])
    # إنشاء الخريطة
    start_coords = [28.0339, 1.6596] # مركز الجزائر
    if 'latitude' in curr_w and 'longitude' in curr_w:
        start_coords = [curr_w['latitude'], curr_w['longitude']]
    
    m = folium.Map(location=start_coords, zoom_start=6)
    
    # إضافة علامة للولاية المختارة
    folium.Marker(
        location=start_coords,
        popup=f"{selected_name} - Zone {zone}",
        icon=folium.Icon(color='red', icon='info-sign')
    ).add_to(m)
    
    folium_static(m, width=700)
