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
            try: return json.load(f)
            except: return None
    return None

# --- دالة تصحيح انحراف وتبديل الإحداثيات (بناءً على جغرافيا الجزائر) ---
def smart_fix_coords(lat, lon):
    try:
        v1, v2 = float(lat), float(lon)
        # في الجزائر: خط العرض (Latitude) دائماً بين 18 و 38
        # إذا كانت القيمة الثانية (v2) هي التي تقع في هذا النطاق، نقوم بالتبديل تلقائياً
        if 18 <= v2 <= 38 and not (18 <= v1 <= 38):
            return v2, v1
        return v1, v2
    except:
        return 36.7, 3.0  # إحداثيات العاصمة كاحتياط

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

# تحميل الملفات الأساسية
wilayas_list = get_comprehensive_wilayas()
all_communes = load_data('communes_enriched.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'location': "الموقع والظروف المناخية",
        'wilaya': "الولاية", 'commune': "البلدية",
        'parois': "خصائص الجدار (الغلاف المادي)",
        'dimensions': "أبعاد الهيكل", 'material': "المادة الأساسية",
        'thickness': "سمك المادة (cm)", 'contact': "نوع التلامس",
        'calc': "إجراء التحليل التقني", 'result_u': "معامل الانتقال (U)",
        'result_c': "الحد المرجعي (c)", 'compliant': "مطابق للمواصفات",
        'non_compliant': "غير مطابق - يحتاج عزل",
        'exterior': "تلامس خارجي مباشر", 'unheated': "تلامس مع فضاء غير مدفأ",
        'map_title': "موقع البناء (Google Satellite)", 'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "République Algérienne - CNERIB",
        'location': "Localisation & Climat",
        'wilaya': "Wilaya", 'commune': "Commune",
        'parois': "Caractéristiques de la Paroi",
        'dimensions': "Dimensions", 'material': "Matériau",
        'thickness': "Épaisseur (cm)", 'contact': "Contact",
        'calc': "Lancer l'Analyse", 'result_u': "Coeff. U",
        'result_c': "Limite (c)", 'compliant': "Conforme",
        'non_compliant': "Non Conforme",
        'exterior': "Extérieur", 'unheated': "Local non chauffé",
        'map_title': "Localisation (Satellite)", 'dir': 'ltr'
    },
    'en': {
        'title': "Building Thermal Analyzer (DTR C 3.2/4)",
        'subtitle': "Algerian Republic - CNERIB",
        'location': "Location & Climate",
        'wilaya': "Wilaya", 'commune': "Commune",
        'parois': "Wall Characteristics",
        'dimensions': "Dimensions", 'material': "Material",
        'thickness': "Thickness (cm)", 'contact': "Contact Type",
        'calc': "Run Analysis", 'result_u': "U-Value",
        'result_c': "Ref Limit (c)", 'compliant': "Compliant",
        'non_compliant': "Non-Compliant",
        'exterior': "Exterior", 'unheated': "Unheated Space",
        'map_title': "Location (Google Satellite)", 'dir': 'ltr'
    }
}

with st.sidebar:
    st.title("🌐 Settings / الإعدادات")
    lang_choice = st.selectbox("Select Language", options=["العربية", "Français", "English"])
    if lang_choice == "العربية": st.session_state.lang = 'ar'
    elif lang_choice == "Français": st.session_state.lang = 'fr'
    else: st.session_state.lang = 'en'

L = texts[st.session_state.lang]

# --- تصميم واجهة المستخدم CSS ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    .main {{ direction: {L['dir']}; }}
    * {{ font-family: 'Cairo', sans-serif; }}
    .header-box {{
        background: linear-gradient(90deg, #1e3d2b 0%, #2e7d32 100%);
        color: white; padding: 25px; border-radius: 12px;
        text-align: center; border-bottom: 5px solid #d32f2f; margin-bottom: 20px;
    }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

col_map, col_inputs = st.columns([1.3, 1], gap="medium")

with col_inputs:
    st.markdown(f"### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_options = {str(w['id']).zfill(2): w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_list}
            sel_w_id = st.selectbox(L['wilaya'], list(w_options.keys()), format_func=lambda x: f"{x} - {w_options[x]}")
            curr_w = next(w for w in wilayas_list if str(w['id']).zfill(2) == sel_w_id)
            
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            elevation = curr_w.get('elevation', 0)

            if all_communes:
                rel_communes = [c for c in all_communes if str(c['wilaya_id']).zfill(2) == sel_w_id or str(c['wilaya_id']) == str(int(sel_w_id))]
                if rel_communes:
                    sel_c = st.selectbox(L['commune'], rel_communes, format_func=lambda x: x['ar_name'] if st.session_state.lang == 'ar' else x['name'])
                    lat, lon = sel_c['latitude'], sel_c['longitude']
                    elevation = sel_c.get('elevation', elevation)
            
            zone = curr_w.get('thermal_zone_winter', 'A')
            st.info(f"Zone: **{zone}** | Elevation: **{elevation}m**")

    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 25.0)
            contact_type = st.radio(L['contact'], [L['exterior'], L['unheated']])
            rsi_rse = 0.17 if contact_type == L['exterior'] else 0.22

    if st.button(L['calc'], use_container_width=True):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        ref_table = verification_data.get('c_parois_verticales', {}).get('logement_individuel', {}) if verification_data else {}
        target_c = ref_table.get(zone, 1.2)
        
        st.divider()
        st.metric(L['result_u'], f"{u_val:.3f} W/m²°C")
        is_ok = u_val <= target_c
        color = "#2e7d32" if is_ok else "#d32f2f"
        st.markdown(f"<div style='background:{color}; color:white; padding:15px; border-radius:8px; text-align:center;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"### {L['map_title']}")
    
    # تصحيح الإحداثيات المقلوبة (التبديل بين Lat و Lon عند الضرورة)
    lat_fixed, lon_fixed = smart_fix_coords(lat, lon)
    
    # إنشاء الخريطة باستخدام Google Satellite Tiles
    google_tile = "https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}"
    m = folium.Map(
        location=[lat_fixed, lon_fixed], 
        zoom_start=16, 
        tiles=google_tile, 
        attr='Google Satellite'
    )
    folium.Marker([lat_fixed, lon_fixed], icon=folium.Icon(color='red', icon='home')).add_to(m)
    
    # استخدام مفتاح فريد (Key) لضمان تحديث الخريطة فورياً عند تغيير الموقع
    folium_static(m, width=700, height=480, key=f"map_{lat_fixed}_{lon_fixed}")
    
    st.markdown(f"### {L['dimensions']}")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        c1.number_input("H (m)", 1.0, 50.0, 3.2)
        c2.number_input("W (m)", 1.0, 100.0, 12.0)
