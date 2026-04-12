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

# دالة ذكية لإصلاح انعكاس الإحداثيات
def fix_coords(val1, val2):
    """تضمن وضع خط العرض وخط الطول في مكانهما الصحيح للجزائر"""
    try:
        v1, v2 = float(val1), float(val2)
        # في الجزائر: خط العرض (Lat) دائماً بين 18 و 38
        # خط الطول (Lon) دائماً بين -9 و 12
        if 18 <= v1 <= 38: 
            return v1, v2 # v1 هو Lat
        elif 18 <= v2 <= 38:
            return v2, v1 # v2 هو Lat
        return v1, v2 # حالة افتراضية
    except:
        return 36.7, 3.0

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

# تحميل الملفات
wilayas_list = get_comprehensive_wilayas()
all_communes = load_data('communes_enriched.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'location': "الموقع والظروف المناخية",
        'wilaya': "الولاية", 'commune': "البلدية",
        'parois': "خصائص الجدار", 'material': "المادة", 'thickness': "السمك (cm)",
        'calc': "إجراء التحليل", 'result_u': "معامل (U)", 'compliant': "مطابق",
        'non_compliant': "غير مطابق", 'map_title': "الموقع (قمر صناعي)", 'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "République Algérienne - CNERIB",
        'location': "Localisation", 'wilaya': "Wilaya", 'commune': "Commune",
        'parois': "Paroi", 'material': "Matériau", 'thickness': "Épaisseur (cm)",
        'calc': "Analyser", 'result_u': "Coeff U", 'compliant': "Conforme",
        'non_compliant': "Non Conforme", 'map_title': "Vue Satellite", 'dir': 'ltr'
    }
}

L = texts['ar'] if st.session_state.lang == 'ar' else texts['fr']

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    .main {{ direction: {L['dir']}; font-family: 'Cairo', sans-serif; }}
    .header-box {{ background: #1a365d; color: white; padding: 20px; border-radius: 10px; text-align: center; border-bottom: 5px solid #d32f2f; }}
    </style>
    <div class="header-box"><h1>{L['title']}</h1><p>{L['subtitle']}</p></div>
""", unsafe_allow_html=True)

col_map, col_inputs = st.columns([1.3, 1])

with col_inputs:
    st.markdown(f"### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_options = {str(w['id']).zfill(2): w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_list}
            sel_w_id = st.selectbox(L['wilaya'], list(w_options.keys()), format_func=lambda x: f"{x} - {w_options[x]}")
            curr_w = next(w for w in wilayas_list if str(w['id']).zfill(2) == sel_w_id)
            
            # فلترة البلديات وتصحيح الإحداثيات
            rel_communes = [c for c in all_communes if str(c['wilaya_id']).zfill(2) == sel_w_id]
            if rel_communes:
                sel_c = st.selectbox(L['commune'], rel_communes, format_func=lambda x: x['ar_name'])
                # استخدام الدالة الذكية لضمان عدم انعكاس الإحداثيات
                lat, lon = fix_coords(sel_c['latitude'], sel_c['longitude'])
                elevation = sel_c.get('elevation', 0)
            else:
                lat, lon = fix_coords(curr_w.get('latitude'), curr_w.get('longitude'))
                elevation = curr_w.get('elevation', 0)
            
            zone = curr_w.get('thermal_zone_winter', 'A')
            st.success(f"المنطقة المناخية: {zone} | الارتفاع: {elevation}م")

    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 5.0, 100.0, 20.0)
            
    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + 0.17)
        st.metric(L['result_u'], f"{u_val:.3f} W/m²°C")

with col_map:
    st.markdown(f"### {L['map_title']}")
    # الخريطة الآن ستظهر في الموقع الصحيح للبلدية دون انعكاس
    m = folium.Map(location=[lat, lon], zoom_start=14, 
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', 
                   attr='Esri Satellite')
    folium.Marker([lat, lon], popup=sel_c['ar_name'] if rel_communes else curr_w['name_ar']).add_to(m)
    folium_static(m, width=750, height=500)
