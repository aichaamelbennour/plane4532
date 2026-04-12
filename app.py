import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", page_icon="🇩🇿", layout="wide")

# --- دالة تصحيح الإحداثيات الذكية ---
def validate_coordinates(lat, lon):
    """
    تتحقق من صحة الإحداثيات وتصححها إذا كانت مقلوبة.
    الجزائر جغرافياً: Latitude (18 to 38), Longitude (-9 to 12)
    """
    try:
        lat, lon = float(lat), float(lon)
        # إذا كان خط العرض يقع في نطاق خط الطول الجزائري والعكس، نقوم بالتبديل
        if (18 <= lon <= 38) and (-9 <= lat <= 12):
            return lon, lat
        return lat, lon
    except (ValueError, TypeError):
        return 36.7, 3.0 # إحداثيات العاصمة كمرجع في حال الخطأ

# --- تحميل البيانات ---
@st.cache_data
def load_json_data(file_path):
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

# تحميل ملف البلديات المثرى (communes_enriched.json)
communes_raw = load_json_data('communes_enriched.json')
materials_data = load_json_data('dtr_materiaux.json')
verification_data = load_json_data('dtr_verification.json')

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'loc_section': "تحديد الموقع الإداري والجغرافي",
        'tech_section': "المواصفات التقنية للغلاف",
        'dim_section': "الأبعاد الهندسية",
        'wilaya_label': "الولاية",
        'commune_label': "البلدية",
        'material': "المادة الأساسية",
        'thickness': "السمك (cm)",
        'calc_btn': "إجراء التحليل الحراري",
        'map_view': "معاينة الموقع عبر الأقمار الصناعية",
        'dir': 'rtl', 'font': 'Cairo'
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "RÉPUBLIQUE ALGÉRIENNE - CNERIB",
        'loc_section': "Localisation Administrative",
        'tech_section': "Spécifications Techniques",
        'dim_section': "Dimensions Géométriques",
        'wilaya_label': "Wilaya",
        'commune_label': "Commune",
        'material': "Matériau",
        'thickness': "Épaisseur (cm)",
        'calc_btn': "Lancer l'Analyse",
        'map_view': "Vue Satellite",
        'dir': 'ltr', 'font': 'Roboto'
    },
    'en': {
        'title': "Thermal Building Analyzer",
        'subtitle': "ALGERIAN REPUBLIC - CNERIB",
        'loc_section': "Location & Geography",
        'tech_section': "Technical Specifications",
        'dim_section': "Geometric Dimensions",
        'wilaya_label': "Wilaya",
        'commune_label': "Commune",
        'material': "Material",
        'thickness': "Thickness (cm)",
        'calc_btn': "Run Analysis",
        'map_view': "Satellite View",
        'dir': 'ltr', 'font': 'Roboto'
    }
}

with st.sidebar:
    st.markdown("### Language / اللغة")
    lang_choice = st.radio("Select Language", ["العربية", "Français", "English"], label_visibility="collapsed")
    st.session_state.lang = 'ar' if lang_choice == "العربية" else 'fr' if lang_choice == "Français" else 'en'

L = texts[st.session_state.lang]

# --- واجهة المستخدم CSS ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&family=Roboto:wght@400;700&display=swap');
    .main {{ direction: {L['dir']}; font-family: '{L['font']}', sans-serif; background-color: #f8f9fa; }}
    .header-box {{
        background: linear-gradient(90deg, #006233 0%, #004d28 100%);
        color: white; padding: 2.5rem; border-radius: 15px;
        text-align: center; border-bottom: 6px solid #d21034; margin-bottom: 2rem;
    }}
    .stButton>button {{
        background: #d21034 !important; color: white !important;
        font-weight: bold !important; border-radius: 8px !important;
        padding: 0.7rem 2rem !important; border: none !important; width: 100%;
    }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- معالجة البيانات ---
if communes_raw:
    # 1. قائمة الولايات الفريدة
    wilaya_ids = sorted(list(set(c['wilaya_id'] for c in communes_raw)), key=int)
    
    col_inputs, col_map = st.columns([1, 1.2], gap="large")

    with col_inputs:
        st.subheader(L['loc_section'])
        with st.container(border=True):
            # اختيار الولاية
            sel_w_id = st.selectbox(L['wilaya_label'], wilaya_ids, format_func=lambda x: f"Wilaya {x}")
            
            # تصفية البلديات التابعة للولاية المختارة فقط
            relevant_communes = [c for c in communes_raw if str(c['wilaya_id']) == str(sel_w_id)]
            c_names = [c['ar_name'] if st.session_state.lang == 'ar' else c['name'] for c in relevant_communes]
            sel_c_name = st.selectbox(L['commune_label'], c_names)
            
            # جلب بيانات البلدية المختارة
            curr_c = next(c for c in relevant_communes if (c['ar_name'] if st.session_state.lang == 'ar' else c['name']) == sel_c_name)
            
            # تصحيح الإحداثيات آلياً
            lat, lon = validate_coordinates(curr_c.get('latitude'), curr_c.get('longitude'))
            
            st.info(f"Elevation: {curr_c.get('elevation', 0)}m | Lat: {lat:.4f} | Lon: {lon:.4f}")

        st.subheader(L['tech_section'])
        with st.container(border=True):
            st.selectbox(L['material'], ["Béton armé", "Brique creuse 15cm", "Pierre locale"])
            st.number_input(L['thickness'], 5.0, 100.0, 25.0)

        if st.button(L['calc_btn']):
            st.toast("Processing Thermal Analysis...")

    with col_map:
        st.subheader(L['map_view'])
        # إنشاء الخريطة باستخدام ESRI Satellite لإعطاء مظهر احترافي
        m = folium.Map(location=[lat, lon], zoom_start=13, 
                       tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', 
                       attr='Esri Satellite')
        
        folium.Marker(
            [lat, lon], 
            popup=f"{sel_c_name}",
            icon=folium.Icon(color='red', icon='info-sign')
        ).add_to(m)
        
        folium_static(m, width=700, height=450)
        
        st.subheader(L['dim_section'])
        with st.container(border=True):
            c1, c2, c3 = st.columns(3)
            c1.number_input("H (m)", 1.0, 50.0, 3.2)
            c2.number_input("W (m)", 1.0, 100.0, 10.0)
            c3.number_input("L (m)", 1.0, 100.0, 15.0)
else:
    st.error("Missing 'communes_enriched.json' file. Please upload the data.")
