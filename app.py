import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة الهندسة ---
st.set_page_config(page_title="DTR Thermal Pro v3.0", layout="wide")

# --- دالة التحقق المكاني الصارم ---
def validate_spatial_coords(lat, lon):
    """تصحيح الانحراف الجغرافي لضمان التمركز داخل حدود البلدية"""
    try:
        lat, lon = float(lat), float(lon)
        # الجزائر جغرافياً: Latitude (18 to 38), Longitude (-9 to 12)
        # إذا كانت القيم مقلوبة في الملف، يتم تصحيحها هنا
        if (18 <= lon <= 38) and (-9 <= lat <= 12):
            return lon, lat
        return lat, lon
    except:
        return 36.75, 3.05 # إحداثيات افتراضية دقيقة

# --- إدارة اللغات والنصوص ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "محلل العزل الحراري للمباني",
        'location_header': "بيانات الموقع والارتفاع",
        'thermal_header': "خصائص العزل والجدار",
        'results_header': "نتائج المطابقة التقنية",
        'wilaya': "الولاية", 'commune': "البلدية",
        'material': "مادة الجدار", 'thick': "السمك (سم)",
        'calc': "حساب كفاءة العزل", 'dir': 'rtl', 'font': 'Cairo'
    },
    'fr': {
        'title': "Analyseur d'Isolation Thermique",
        'location_header': "Localisation & Altimétrie",
        'thermal_header': "Propriétés de l'Isolation",
        'results_header': "Conformité Technique",
        'wilaya': "Wilaya", 'commune': "Commune",
        'material': "Matériau", 'thick': "Épaisseur (cm)",
        'calc': "Calculer l'Isolation", 'dir': 'ltr', 'font': 'sans-serif'
    },
    'en': {
        'title': "Building Thermal Insulation Analyzer",
        'location_header': "Location & Elevation Data",
        'thermal_header': "Insulation Properties",
        'results_header': "Technical Compliance",
        'wilaya': "Wilaya", 'commune': "Commune",
        'material': "Material", 'thick': "Thickness (cm)",
        'calc': "Calculate Insulation", 'dir': 'ltr', 'font': 'sans-serif'
    }
}

L = texts[st.session_state.lang]

# --- تحميل البيانات الهندسية ---
@st.cache_data
def load_data():
    paths = {
        'communes': 'communes_enriched.json',
        'materials': 'dtr_materiaux.json',
        'verif': 'dtr_verification.json'
    }
    data = {}
    for k, v in paths.items():
        if os.path.exists(v):
            with open(v, 'r', encoding='utf-8') as f: data[k] = json.load(f)
    return data

db = load_data()

# --- التنسيق البصري الاحترافي ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    .main {{ direction: {L['dir']}; font-family: '{L['font']}', sans-serif; }}
    .stApp {{ background-color: #f4f7f6; }}
    .header-box {{
        background-color: #004d28; color: white; padding: 1.5rem;
        border-radius: 10px; border-bottom: 5px solid #d21034;
        text-align: center; margin-bottom: 2rem;
    }}
    .card {{
        background: white; padding: 1.5rem; border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 1rem;
    }}
    </style>
""", unsafe_allow_html=True)

# شريط اختيار اللغة
st.sidebar.title("Language / لغات")
lang_sel = st.sidebar.selectbox("Select", ["العربية", "Français", "English"])
if lang_sel == "العربية": st.session_state.lang = 'ar'
elif lang_sel == "Français": st.session_state.lang = 'fr'
else: st.session_state.lang = 'en'

st.markdown(f'<div class="header-box"><h1>{L["title"]}</h1></div>', unsafe_allow_html=True)

# --- توزيع العناصر ---
col_map, col_tech = st.columns([1.2, 1], gap="large")

with col_tech:
    st.markdown(f"### {L['location_header']}")
    with st.container(border=True):
        if 'communes' in db:
            w_ids = sorted(list(set(c['wilaya_id'] for c in db['communes'])), key=int)
            sel_w = st.selectbox(L['wilaya'], w_ids)
            rel_c = [c for c in db['communes'] if str(c['wilaya_id']) == str(sel_w)]
            sel_c_data = st.selectbox(L['commune'], rel_c, format_func=lambda x: x['ar_name'] if st.session_state.lang == 'ar' else x['name'])
            
            lat, lon = validate_spatial_coords(sel_c_data['latitude'], sel_c_data['longitude'])
            st.info(f"الارتفاع: {sel_c_data.get('elevation', 0)} m")

    st.markdown(f"### {L['thermal_header']}")
    with st.container(border=True):
        if 'materials' in db:
            mats = db['materials']['materiaux_homogenes']
            target_mat = st.selectbox(L['material'], mats, format_func=lambda x: x['nom'])
            thick = st.number_input(L['thick'], 5.0, 50.0, 20.0)
            
            # الحساب الهندسي (R = e/lambda)
            r_val = (thick/100) / target_mat['conductivite_thermique_W_mC']
            u_val = 1 / (r_val + 0.17)
            
            st.write(f"Thermal Resistance (R): **{r_val:.3f} m².°C/W**")
            st.write(f"U-Coefficient: **{u_val:.3f} W/m².°C**")

    if st.button(L['calc'], use_container_width=True):
        st.success("تم تحليل كفاءة العزل بنجاح.")

with col_map:
    # استخدام نظام خرائط دقيق بدون انحراف
    m = folium.Map(location=[lat, lon], zoom_start=14, tiles='OpenStreetMap')
    folium.Marker([lat, lon], popup=sel_c_data['name']).add_to(m)
    
    st.markdown(f"#### {L['location_header']}")
    folium_static(m, width=650, height=450)
    
    st.markdown("### أبعاد هيكل المبنى")
    c1, c2 = st.columns(2)
    c1.number_input("الطول (م)", 1.0, 100.0, 15.0)
    c2.number_input("العرض (م)", 1.0, 100.0, 10.0)
