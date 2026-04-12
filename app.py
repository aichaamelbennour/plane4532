import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", page_icon="🇩🇿", layout="wide")

# --- دالة تحميل البيانات ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

# تحميل البيانات الأساسية
all_data = load_data('communes_enriched.json')  # الملف الجديد
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# قائمة الولايات (استخراجها من الملف)
def get_wilaya_list(data):
    if not data: return []
    # إنشاء قاموس فريد للولايات
    wilayas = {}
    for item in data:
        w_id = item['wilaya_id']
        if w_id not in wilayas:
            wilayas[w_id] = item['ar_name'] if st.session_state.lang == 'ar' else item['name']
    return sorted([{'id': k, 'name': v} for k, v in wilayas.items()], key=lambda x: int(x['id']))

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'location': "الموقع الجغرافي والتقسيم الإداري",
        'wilaya': "الولاية",
        'commune': "البلدية",
        'parois': "خصائص الجدار (الغلاف المادي)",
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
        'map_title': "الموقع (رؤية فضائية)",
        'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "République Algérienne Démocratique et Populaire - CNERIB",
        'location': "Localisation & Administration",
        'wilaya': "Wilaya",
        'commune': "Commune",
        'parois': "Caractéristiques de la Paroi",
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
        'map_title': "Localisation (Vue Satellite)",
        'dir': 'ltr'
    }
}

L = texts[st.session_state.lang]

# --- تصميم CSS ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    .main {{ direction: {L['dir']}; font-family: 'Cairo', sans-serif; }}
    .header-box {{
        background: linear-gradient(90deg, #006233 0%, #004d28 100%);
        color: white; padding: 25px; border-radius: 15px;
        text-align: center; border-bottom: 5px solid #d21034; margin-bottom: 20px;
    }}
    .stMetric {{ background: #f8f9fa; padding: 10px; border-radius: 10px; border: 1px solid #eee; }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- شريط جانبي ---
with st.sidebar:
    st.write("### 🌐 Language / اللغة")
    if st.button("العربية"): st.session_state.lang = 'ar'
    if st.button("Français"): st.session_state.lang = 'fr'

# --- توزيع الواجهة ---
col_map, col_inputs = st.columns([1.3, 1], gap="large")

with col_inputs:
    st.markdown(f"### 📍 {L['location']}")
    with st.container(border=True):
        if all_data:
            wilayas = get_wilaya_list(all_data)
            w_names = [f"{w['id']} - {w['name']}" for w in wilayas]
            sel_w_str = st.selectbox(L['wilaya'], w_names)
            sel_w_id = sel_w_str.split(" - ")[0]

            # تصفية البلديات بناءً على الولاية المختارة
            communes = [c for c in all_data if c['wilaya_id'] == sel_w_id]
            c_names = [c['ar_name'] if st.session_state.lang == 'ar' else c['name'] for c in communes]
            sel_c_name = st.selectbox(L['commune'], c_names)
            
            # الحصول على بيانات البلدية المختارة
            curr_c = next(c for c in communes if (c['ar_name'] if st.session_state.lang == 'ar' else c['name']) == sel_c_name)
            
            # افتراض المنطقة الحرارية بناءً على الولاية (يمكن تعديل المنطق لاحقاً)
            zone = "A" if int(sel_w_id) < 20 else "B" if int(sel_w_id) < 40 else "C"
            
            st.success(f"📍 {sel_c_name} | Elevation: {curr_c.get('elevation', 'N/A')}m")

    st.markdown(f"### 🧱 {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            contact_type = st.radio(L['contact'], [L['exterior'], L['unheated']])
            rsi_rse = 0.17 if contact_type == L['exterior'] else 0.22

    if st.button(L['calc'], use_container_width=True, type="primary"):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        target_c = 1.2 # قيمة افتراضية
        
        st.divider()
        c1, c2 = st.columns(2)
        c1.metric(L['result_u'], f"{u_val:.3f}")
        c2.metric(L['result_c'], f"{target_c}")
        
        is_ok = u_val <= target_c
        msg = L['compliant'] if is_ok else L['non_compliant']
        bg = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{bg}; color:white; padding:15px; border-radius:10px; text-align:center; font-size:20px;'>{msg}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"### 🗺️ {L['map_title']}")
    lat, lon = float(curr_c['latitude']), float(curr_c['longitude'])
    
    # تصحيح بسيط إذا كانت الإحداثيات معكوسة في بعض الملفات
    if lat < 0 and lon > 0: lat, lon = lon, lat 

    m = folium.Map(location=[lat, lon], zoom_start=12, tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', attr='Esri')
    folium.Marker([lat, lon], popup=sel_c_name, icon=folium.Icon(color='red', icon='info-sign')).add_to(m)
    
    st.markdown('<div class="map-frame">', unsafe_allow_html=True)
    folium_static(m, width=700, height=500)
    st.markdown('</div>', unsafe_allow_html=True)
