import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- الإعدادات العامة ---
st.set_page_config(page_title="DTR Thermal Pro", layout="wide")

# --- إدارة اللغات ---
if 'lang' not in st.session_state:
    st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "المركز الوطني للدراسات والأبحاث المتكاملة للبناء - CNERIB",
        'location_sect': "الموقع والتقسيم الإداري",
        'dim_sect': "أبعاد وهيكل المبنى",
        'parois_sect': "خصائص الغلاف المادي",
        'wilaya': "الولاية",
        'daira': "الدائرة",
        'commune': "البلدية",
        'height': "الارتفاع (m)",
        'width': "العرض (m)",
        'length': "الطول (m)",
        'material': "المادة الأساسية",
        'thickness': "السمك (cm)",
        'contact': "نوع التلامس",
        'ext': "خارجي",
        'unheated': "فضاء غير مدفأ",
        'analyze': "تحليل البيانات",
        'u_coeff': "معامل الانتقال U",
        'limit': "الحد المرجعي C",
        'status': "الحالة",
        'ok': "مطابق للمواصفات",
        'no': "غير مطابق - يحتاج عزل",
        'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "CNERIB - Algérie",
        'location_sect': "Localisation & Administration",
        'dim_sect': "Dimensions du Bâtiment",
        'parois_sect': "Caractéristiques de la Paroi",
        'wilaya': "Wilaya",
        'daira': "Daïra",
        'commune': "Commune",
        'height': "Hauteur (m)",
        'width': "Largeur (m)",
        'length': "Longueur (m)",
        'material': "Matériau",
        'thickness': "Épaisseur (cm)",
        'contact': "Type de Contact",
        'ext': "Extérieur",
        'unheated': "Local non chauffé",
        'analyze': "Calculer",
        'u_coeff': "Coefficient U",
        'limit': "Limite C",
        'status': "Statut",
        'ok': "Conforme",
        'no': "Non Conforme",
        'dir': 'ltr'
    },
    'en': {
        'title': "Building Thermal Analyzer (DTR C 3.2/4)",
        'subtitle': "CNERIB - Algeria",
        'location_sect': "Location & Administration",
        'dim_sect': "Building Dimensions",
        'parois_sect': "Wall Properties",
        'wilaya': "Province",
        'daira': "District",
        'commune': "Municipality",
        'height': "Height (m)",
        'width': "Width (m)",
        'length': "Length (m)",
        'material': "Material",
        'thickness': "Thickness (cm)",
        'contact': "Contact Type",
        'ext': "Exterior",
        'unheated': "Unheated Space",
        'analyze': "Analyze",
        'u_coeff': "U-Coefficient",
        'limit': "C-Limit",
        'status': "Status",
        'ok': "Compliant",
        'no': "Non-Compliant",
        'dir': 'ltr'
    }
}

L = texts[st.session_state.lang]

# --- تصميم CSS احترافي ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;700&display=swap');
    .main {{ direction: {L['dir']}; font-family: 'Roboto', sans-serif; background-color: #0b120b; color: #e0e0e0; }}
    .stApp {{ background-color: #0b120b; }}
    .header-container {{
        background: linear-gradient(90deg, #006233 0%, #004d28 100%);
        padding: 40px; border-radius: 0 0 30px 30px; border-bottom: 5px solid #d21034;
        text-align: center; margin-bottom: 30px;
    }}
    .card {{
        background-color: #1a251a; border-radius: 15px; padding: 25px;
        border-left: 5px solid #006233; margin-bottom: 20px; box-shadow: 0 4px 15px rgba(0,0,0,0.3);
    }}
    h1, h2, h3 {{ color: #ffffff !important; }}
    .stButton>button {{
        background-color: #d21034 !important; color: white !important;
        border-radius: 8px; width: 100%; border: none; font-weight: bold;
    }}
    </style>
    <div class="header-container">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- تحميل البيانات ---
@st.cache_data
def load_geo_data():
    with open('communes_enriched.json', 'r', encoding='utf-8') as f:
        return json.load(f)

geo_data = load_geo_data()

# --- واجهة المستخدم ---
with st.sidebar:
    st.write("### Language / Langue / اللغة")
    if st.button("العربية"): st.session_state.lang = 'ar'
    if st.button("Français"): st.session_state.lang = 'fr'
    if st.button("English"): st.session_state.lang = 'en'

col_left, col_right = st.columns([1, 1.2], gap="large")

with col_left:
    st.markdown(f"### {L['location_sect']}")
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        # منطق الولايات والدوائر والبلديات
        wilayas = sorted(list(set([c['wilaya_id'] for c in geo_data])), key=int)
        sel_w = st.selectbox(L['wilaya'], wilayas)
        
        # في هذا الجزء يتم تصفية البلديات بناءً على الولاية المختارة
        # ملاحظة: الملف المرفق يحتوي على 'name' و 'ar_name'
        current_communes = [c for c in geo_data if c['wilaya_id'] == sel_w]
        c_names = [c['ar_name'] if st.session_state.lang == 'ar' else c['name'] for c in current_communes]
        sel_c = st.selectbox(L['commune'], c_names)
        
        curr_c_data = next(item for item in current_communes if (item['ar_name'] if st.session_state.lang == 'ar' else item['name']) == sel_c)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"### {L['dim_sect']}")
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        h = c1.number_input(L['height'], 1.0, 100.0, 3.0)
        w = c2.number_input(L['width'], 1.0, 200.0, 10.0)
        l = c3.number_input(L['length'], 1.0, 200.0, 15.0)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"### {L['parois_sect']}")
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        material = st.selectbox(L['material'], ["Béton", "Brique", "Pierre"])
        thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
        contact = st.radio(L['contact'], [L['ext'], L['unheated']], horizontal=True)
        st.markdown('</div>', unsafe_allow_html=True)

with col_right:
    st.markdown(f"### Visualisation")
    # تصحيح الإحداثيات: الملف المرفق لديه خطوط طول وعرض دقيقة
    lat, lon = float(curr_c_data['latitude']), float(curr_c_data['longitude'])
    
    m = folium.Map(location=[lat, lon], zoom_start=13, tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', attr='Esri')
    folium.Marker([lat, lon], popup=sel_c).add_to(m)
    
    folium_static(m, width=650, height=450)
    
    if st.button(L['analyze']):
        st.markdown('<div class="card">', unsafe_allow_html=True)
        # حسابات افتراضية بناءً على DTR
        u_val = 0.85 # مثال
        limit = 1.2
        is_ok = u_val <= limit
        
        st.metric(L['u_coeff'], f"{u_val} W/m²K")
        st.metric(L['limit'], f"{limit}")
        
        res_color = "#006233" if is_ok else "#d21034"
        st.markdown(f"""
            <div style="background:{res_color}; color:white; padding:15px; border-radius:10px; text-align:center;">
                <strong>{L['status']}: {L['ok'] if is_ok else L['no']}</strong>
            </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
