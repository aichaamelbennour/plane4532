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

def get_comprehensive_wilayas():
    base = load_data('data_communes_algeria.json')
    if not base: return []
    
    wilayas = base.get('wilayas', [])
    zone_map = {}
    
    # تحميل المناطق من الملفات (A, B, C)
    for z_file, z_name in [('communes_zone_A.json', 'A'), ('communes_zone_A1.json', 'A1'), 
                           ('communes_zone_B.json', 'B'), ('communes_zone_C.json', 'C')]:
        data = load_data(z_file)
        if data:
            for item in data:
                if 'id' in item: zone_map[item['id']] = z_name
    
    for w in wilayas:
        w['thermal_zone_winter'] = zone_map.get(w['id'], w.get('thermal_zone_winter', 'A'))
    return wilayas

# تحميل الملفات الأساسية
wilayas_list = get_comprehensive_wilayas()
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- إدارة اللغات (إضافة الإنجليزية) ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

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
        'map_title': "الموقع الجغرافي (رؤية فضائية)",
        'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "République Algérienne Démocratique et Populaire - CNERIB",
        'location': "Localisation & Climat",
        'parois': "Caractéristiques de la Paroi",
        'dimensions': "Dimensions du bâtiment",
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
    },
    'en': {
        'title': "Building Thermal Analyzer (DTR C 3.2/4)",
        'subtitle': "People's Democratic Republic of Algeria - CNERIB",
        'location': "Location & Climate Conditions",
        'parois': "Wall Characteristics",
        'dimensions': "Building Dimensions",
        'material': "Primary Material",
        'thickness': "Thickness (cm)",
        'contact': "Contact Type",
        'calc': "Run Technical Analysis",
        'result_u': "U-Coefficient",
        'result_c': "Reference Limit (c)",
        'compliant': "Compliant with Standards",
        'non_compliant': "Non-Compliant - Needs Insulation",
        'exterior': "Direct Exterior Contact",
        'unheated': "Contact with Unheated Space",
        'map_title': "Geographical Location (Satellite View)",
        'dir': 'ltr'
    }
}

# شريط جانبي لاختيار اللغة
with st.sidebar:
    st.title("🌐 Settings / الإعدادات")
    lang_choice = st.selectbox("Select Language / اختر اللغة", 
                               options=["العربية", "Français", "English"], 
                               index=0 if st.session_state.lang == 'ar' else 1 if st.session_state.lang == 'fr' else 2)
    
    if lang_choice == "العربية": st.session_state.lang = 'ar'
    elif lang_choice == "Français": st.session_state.lang = 'fr'
    else: st.session_state.lang = 'en'

L = texts[st.session_state.lang]

# --- تصميم CSS مع دعم RTL/LTR ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&family=Tajawal:wght@400;700&display=swap');
    
    .main {{
        direction: {L['dir']};
    }}
    * {{ font-family: 'Cairo', 'Tajawal', sans-serif; }}
    
    .header-box {{
        background: linear-gradient(90deg, #006233 0%, #008542 100%);
        color: white !important; padding: 30px; border-radius: 15px;
        text-align: center; border-bottom: 6px solid #d21034; margin-bottom: 25px;
    }}
    .map-frame {{
        border: 4px solid #ffffff; border-radius: 15px; overflow: hidden;
        box-shadow: 0 8px 20px rgba(0,0,0,0.2);
    }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- توزيع الواجهة ---
col_map, col_inputs = st.columns([1.2, 1], gap="large")

with col_inputs:
    st.markdown(f"### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            # عرض اسم الولاية حسب اللغة المختارة
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang == 'ar' else 'name']}" for w in wilayas_list]
            sel_w_name = st.selectbox("Wilaya", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w_name)
            
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.info(f"Zone: **{zone}** | Elevation: **{curr_w.get('elevation', 0)}m**")

    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            # يمكن تخصيص أسماء المواد في ملف JSON لاحقاً لتكون بلغات متعددة
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            contact_type = st.radio(L['contact'], [L['exterior'], L['unheated']])
            rsi_rse = 0.17 if contact_type == L['exterior'] else 0.22

    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        
        target_c = 1.2
        if verification_data and 'c_parois_verticales' in verification_data:
            ref = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref.get(zone, ref.get(zone[0], 1.2))

        st.divider()
        st.metric(L['result_u'], f"{u_val:.3f} W/m²°C")
        st.metric(L['result_c'], f"{target_c}")
        
        is_ok = u_val <= target_c
        color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{color}; color:white; padding:20px; border-radius:10px; text-align:center; font-size:22px; font-weight:bold;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"### {L['map_title']}")
    st.markdown('<div class="map-frame">', unsafe_allow_html=True)
    m = folium.Map(location=[lat, lon], zoom_start=9, tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', attr='Esri Satellite')
    folium.Marker([lat, lon], popup=f"{curr_w['name_ar']} - Zone {zone}", icon=folium.Icon(color='red')).add_to(m)
    folium_static(m, width=700, height=500)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown(f"### {L['dimensions']}")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        c1.number_input("H (m)", 1.0, 50.0, 3.0)
        c2.number_input("W (m)", 1.0, 100.0, 5.0)
