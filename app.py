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

# --- Logic for Thermal Zones Correction ---
# تصحيح المنطقة بناءً على البيانات الرسمية (شمال، هضاب، جنوب)
def get_verified_zone(w_id, lat, elevation):
    if lat > 35.5: 
        return "A" if elevation < 600 else "B"
    elif 33.5 < lat <= 35.5:
        return "B" if elevation < 900 else "C"
    else:
        return "C" # المناطق الصحراوية والجنوب الكبير

# --- Language Management ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
def set_lang(lang_code): st.session_state.lang = lang_code

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'location': "الموقع والظروف المناخية",
        'parois': "خصائص الجدار (الغلاف المادي)",
        'dimensions': "أبعاد الهيكل",
        'material': "المادة الأساسية",
        'thickness': "سمك المادة (cm)",
        'contact': "نوع التلامس",
        'calc': "إجراء التحليل التقني",
        'result_u': "معامل الانتقال (U)",
        'result_c': "الحد المرجعي (c)",
        'compliant': "مطابق للمواصفات",
        'non_compliant': "غير مطابق - يحتاج عزل",
        'exterior': "تلامس خارجي مباشر",
        'unheated': "تلامس مع فضاء غير مدفأ",
        'details': "تفاصيل الحساب",
        'map_title': "الموقع الجغرافي (رؤية فضائية)"
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "République Algérienne Démocratique et Populaire - CNERIB",
        'location': "Localisation & Climat",
        'parois': "Caractéristiques de la Paroi",
        'dimensions': "Dimensions",
        'material': "Matériau Principal",
        'thickness': "Épaisseur (cm)",
        'contact': "Type de Contact",
        'calc': "Lancer l'Analyse",
        'result_u': "Coeff. U",
        'result_c': "Limite (c)",
        'compliant': "Conforme aux Normes",
        'non_compliant': "Non Conforme - Isolation requise",
        'exterior': "Contact extérieur",
        'unheated': "Local non chauffé",
        'details': "Détails des calculs",
        'map_title': "Localisation (Vue Satellite)"
    }
}
L = texts[st.session_state.lang]

# --- CSS for Professional Look ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
    * {{ font-family: 'Tajawal', sans-serif; }}
    .header-box {{
        background: linear-gradient(90deg, #006233 0%, #008542 100%);
        color: white !important; padding: 30px; border-radius: 15px;
        text-align: center; border-bottom: 6px solid #d21034; margin-bottom: 25px;
    }}
    .header-box h1 {{ color: white !important; margin: 0; }}
    .header-box p {{ color: #eeeeee !important; margin: 5px 0 0 0; opacity: 0.9; }}
    
    .map-frame {{
        border: 4px solid #ffffff;
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 8px 20px rgba(0,0,0,0.2);
    }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.write("Language / اللغة")
    c1, c2 = st.columns(2)
    with c1: st.button("AR", on_click=set_lang, args=('ar',), use_container_width=True)
    with c2: st.button("FR", on_click=set_lang, args=('fr',), use_container_width=True)
    st.divider()
    st.caption("DTR C 3.2/4 Edition 2016")

# --- Layout ---
col_left, col_right = st.columns([1.2, 1], gap="large")

with col_right:
    st.markdown(f"### {L['location']}")
    with st.container(border=True):
        if wilayas_data:
            w_names = [w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_data['wilayas']]
            sel_w = st.selectbox("Wilaya", w_names)
            curr_w = next(w for w in wilayas_data['wilayas'] if w['name' + ('_ar' if st.session_state.lang == 'ar' else '')] == sel_w)
            
            # التصحيح التلقائي للمنطقة الحرارية
            lat = curr_w.get('latitude', 36.7)
            lon = curr_w.get('longitude', 3.0)
            elevation = curr_w.get('elevation', 0)
            zone = get_verified_zone(curr_w['id'], lat, elevation)
            
            st.info(f"Zone: **{zone}** | Elevation: **{elevation}m**")

    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            contact_type = st.radio(L['contact'], [L['exterior'], L['unheated']])
            rsi_rse = 0.17 if contact_type == L['exterior'] else 0.22

    if st.button(L['calc'], use_container_width=True):
        lambda_val = curr_m['conductivite_thermique_W_mC']
        r_material = (thick / 100) / lambda_val
        u_total = 1 / (r_material + rsi_rse)
        
        target_c = 1.2
        if verification_data:
            ref_dict = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref_dict.get(zone, 1.2)

        st.divider()
        st.metric(L['result_u'], f"{u_total:.3f}")
        st.metric(L['result_c'], f"{target_c}")
        
        is_ok = u_total <= target_c
        status_color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{status_color}; color:white; padding:20px; border-radius:10px; text-align:center; font-size:22px; font-weight:bold;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_left:
    st.markdown(f"### {L['map_title']}")
    # إطار الخريطة الاحترافي
    st.markdown('<div class="map-frame">', unsafe_allow_html=True)
    
    # إنشاء خريطة القمر الصناعي
    m = folium.Map(
        location=[lat, lon], 
        zoom_start=9,
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri Satellite'
    )
    
    # إضافة علامة الموقع
    folium.Marker(
        [lat, lon],
        popup=f"{curr_w['name_ar']} - Zone {zone}",
        icon=folium.Icon(color='red', icon='info-sign')
    ).add_to(m)
    
    folium_static(m, width=700, height=550)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # أبعاد الهيكل أسفل الخريطة
    st.markdown(f"### {L['dimensions']}")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        height = c1.number_input("H (m)", 1.0, 50.0, 3.0)
        width = c2.number_input("W (m)", 1.0, 100.0, 5.0)
