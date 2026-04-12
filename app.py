import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Analyzer", layout="wide")

# --- دالة التصحيح الجغرافي الصارم ---
def get_clean_coords(lat, lon):
    """تصحيح الانحراف الناتج عن تبديل الإحداثيات في قواعد البيانات"""
    try:
        lat, lon = float(lat), float(lon)
        # إذا كان خط العرض أصغر من الطول (في حالة الجزائر)، فهما مقلوبان
        if abs(lat) < abs(lon) and (18 <= lon <= 38):
            return lon, lat
        return lat, lon
    except:
        return 36.75, 3.05

# --- تحميل وتحضير البيانات ---
@st.cache_data
def load_and_map_data():
    if os.path.exists('communes_enriched.json'):
        with open('communes_enriched.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
            # بناء قاموس للولايات لتجنب الأرقام
            wilaya_map = {}
            for c in data:
                w_id = str(c['wilaya_id']).zfill(2)
                if w_id not in wilaya_map:
                    wilaya_map[w_id] = c.get('name', f"Wilaya {w_id}")
            return data, wilaya_map
    return [], {}

all_data, wilaya_names = load_and_map_data()

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {'title': "محلل العزل الحراري للمباني", 'wilaya': "الولاية", 'commune': "البلدية", 'calc': "تحليل الغلاف الحراري", 'dir': 'rtl', 'map': "موقع المنشأة (قمر صناعي)"},
    'fr': {'title': "Analyseur d'Isolation Thermique", 'wilaya': "Wilaya", 'commune': "Commune", 'calc': "Analyse Thermique", 'dir': 'ltr', 'map': "Localisation Satellite"},
    'en': {'title': "Thermal Insulation Analyzer", 'wilaya': "Wilaya", 'commune': "Commune", 'calc': "Thermal Analysis", 'dir': 'ltr', 'map': "Satellite Mapping"}
}

# --- التصميم (CSS) ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&family=Cairo:wght@400;700&display=swap');
    .main {{ direction: {texts[st.session_state.lang]['dir']}; font-family: 'Cairo', sans-serif; }}
    .stApp {{ background-color: #f8f9fa; }}
    .header {{ background: #1a365d; color: white; padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 25px; }}
    .sidebar-content {{ background: #ffffff; padding: 20px; border-radius: 10px; border: 1px solid #e2e8f0; }}
    </style>
""", unsafe_allow_html=True)

# اختيار اللغة في الأعلى
l_col1, l_col2 = st.columns([4, 1])
with l_col2:
    lang = st.selectbox("Language", ["العربية", "Français", "English"], label_visibility="collapsed")
    st.session_state.lang = 'ar' if lang == "العربية" else 'fr' if lang == "Français" else 'en'

L = texts[st.session_state.lang]
st.markdown(f'<div class="header"><h1>{L["title"]}</h1></div>', unsafe_allow_html=True)

# --- واجهة الإدخال والنتائج ---
col_sidebar, col_map = st.columns([1, 1.5], gap="large")

with col_sidebar:
    st.markdown("### إعدادات الموقع")
    if all_data:
        # اختيار الولاية بالاسم
        w_list = sorted(list(wilaya_names.keys()))
        sel_w_id = st.selectbox(L['wilaya'], w_list, format_func=lambda x: f"{x} - {wilaya_names[x]}")
        
        # اختيار البلدية
        rel_communes = [c for c in all_data if str(c['wilaya_id']).zfill(2) == sel_w_id]
        sel_c = st.selectbox(L['commune'], rel_communes, format_func=lambda x: x['ar_name'] if st.session_state.lang == 'ar' else x['name'])
        
        # جلب الإحداثيات وتصحيحها
        lat, lon = get_clean_coords(sel_c['latitude'], sel_c['longitude'])
        
        st.info(f"الارتفاع التقني: {sel_c.get('elevation', 0)} متر")
        
    st.markdown("---")
    st.markdown("### مواصفات جدار المبنى")
    st.number_input("سمك المادة العازلة (cm)", 1.0, 50.0, 10.0)
    st.selectbox("نوع المادة", ["Polystyrène", "Laine de roche", "Béton cellulaire"])
    
    if st.button(L['calc'], use_container_width=True):
        st.toast("جاري حساب المعاملات...")

with col_map:
    st.markdown(f"### {L['map']}")
    # إنشاء الخريطة بنمط الأقمار الصناعية ESRI (أكثر دقة)
    m = folium.Map(location=[lat, lon], zoom_start=15, 
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                   attr='Esri Satellite')
    
    folium.Marker([lat, lon], popup=sel_c['name'], icon=folium.Icon(color='red')).add_to(m)
    
    # رسم دائرة تمثل محيط الدراسة التقنية للمبنى
    folium.Circle([lat, lon], radius=200, color='yellow', fill=False).add_to(m)
    
    folium_static(m, width=800, height=500)
    
    st.caption("ملاحظة: الدائرة الصفراء تمثل نطاق التأثير المناخي المحيط بالمبنى.")
