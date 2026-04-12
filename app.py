import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- الإعدادات الأساسية للمتصفح ---
st.set_page_config(page_title="DTR Thermal Analysis", layout="wide")

# --- نظام اللغات والوضع ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
if 'theme' not in st.session_state: st.session_state.theme = 'light'

def set_lang(lang_code): st.session_state.lang = lang_code
def toggle_theme(): st.session_state.theme = 'dark' if st.session_state.theme == 'light' else 'light'

# --- نصوص الواجهة (عربي، فرنسي، إنجليزي) ---
texts = {
    'ar': {
        'title': "نظام التحليل الحراري للمباني",
        'subtitle': "وحدة المطابقة التقنية DTR C 3.2/4 - الجزائر",
        'location': "الموقع الجغرافي",
        'parois': "خصائص الغلاف الحراري",
        'dimensions': "أبعاد الهيكل الإنشائي",
        'material': "المادة الإنشائية",
        'thickness': "السمك (cm)",
        'contact': "محيط التلامس",
        'calc': "بدء عملية التحليل",
        'result_u': "معامل الانتقال U",
        'result_c': "المعيار المرجعي C",
        'compliant': "الحالة: مطابق للمعايير التقنية",
        'non_compliant': "الحالة: غير مطابق - يتطلب معالجة",
        'map_title': "المسح الجغرافي (رؤية فضائية)",
        'exterior': "تلامس خارجي مباشر",
        'unheated': "تلامس داخلي غير مدفأ"
    },
    'fr': {
        'title': "Systeme d'Analyse Thermique",
        'subtitle': "Conformite Reglementaire DTR C 3.2/4 - Algerie",
        'location': "Donnees Geographiques",
        'parois': "Specifications de l'Enveloppe",
        'dimensions': "Dimensions Structurelles",
        'material': "Materiau de Construction",
        'thickness': "Epaisseur (cm)",
        'contact': "Type de Contact",
        'calc': "Lancer l'Analyse",
        'result_u': "Coefficient U",
        'result_c': "Reference C",
        'compliant': "Statut: Conforme aux Normes",
        'non_compliant': "Statut: Non Conforme",
        'map_title': "Surveillance Satellitaire",
        'exterior': "Contact Exterieur",
        'unheated': "Local non Chauffe"
    },
    'en': {
        'title': "Thermal Analysis System",
        'subtitle': "Regulatory Compliance DTR C 3.2/4 - Algeria",
        'location': "Geographical Data",
        'parois': "Envelope Specifications",
        'dimensions': "Structural Dimensions",
        'material': "Building Material",
        'thickness': "Thickness (cm)",
        'contact': "Contact Type",
        'calc': "Start Analysis",
        'result_u': "U-Coefficient",
        'result_c': "Reference C",
        'compliant': "Status: Compliant",
        'non_compliant': "Status: Non-Compliant",
        'map_title': "Satellite Surveillance",
        'exterior': "Exterior Contact",
        'unheated': "Unheated Space"
    }
}
L = texts[st.session_state.lang]

# --- تصميم الواجهة CSS (مستوحى من Zakra) ---
bg_color = "#f8f9fa" if st.session_state.theme == 'light' else "#121212"
text_color = "#1a1a1a" if st.session_state.theme == 'light' else "#ffffff"
card_bg = "#ffffff" if st.session_state.theme == 'light' else "#1e1e1e"

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap');
    
    .stApp {{ background-color: {bg_color}; }}
    
    /* Header الهوية البصرية */
    .top-bar {{
        background-color: #006233;
        border-bottom: 5px solid #d21034;
        padding: 30px;
        text-align: center;
        color: white;
        margin-bottom: 30px;
    }}
    .top-bar h1 {{ font-weight: 700; margin: 0; font-size: 2.5rem; }}
    .top-bar p {{ opacity: 0.9; margin-top: 5px; letter-spacing: 1px; }}

    /* البطاقات */
    .content-card {{
        background: {card_bg};
        padding: 25px;
        border-radius: 4px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border: 1px solid #e0e0e0;
        margin-bottom: 20px;
    }}
    
    /* الخريطة */
    .map-box {{
        border: 2px solid #006233;
        background: #000;
        padding: 5px;
    }}

    /* الأزرار */
    .stButton>button {{
        background-color: #006233 !important;
        color: white !important;
        border-radius: 0px !important;
        font-weight: bold !important;
        border: none !important;
        padding: 10px 25px !important;
    }}
    .stButton>button:hover {{ background-color: #004d28 !important; }}
    
    /* النصوص */
    h4 {{ color: #006233 !important; border-bottom: 2px solid #d21034; padding-bottom: 10px; margin-bottom: 20px; }}
    label {{ color: {text_color} !important; font-weight: 600 !important; }}
    </style>
""", unsafe_allow_html=True)

# --- الشريط الجانبي (تحكم صامت وبدون رموز) ---
with st.sidebar:
    st.markdown("### SYSTEM SETTINGS")
    st.divider()
    st.button("العربية", on_click=set_lang, args=('ar',), use_container_width=True)
    st.button("FRANCAIS", on_click=set_lang, args=('fr',), use_container_width=True)
    st.button("ENGLISH", on_click=set_lang, args=('en',), use_container_width=True)
    st.divider()
    mode_text = "MODE: DAY" if st.session_state.theme == 'dark' else "MODE: NIGHT"
    st.button(mode_text, on_click=toggle_theme, use_container_width=True)

# --- محتوى الصفحة ---
st.markdown(f"""
    <div class="top-bar">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

col_left, col_right = st.columns([1.5, 1], gap="large")

with col_right:
    st.markdown(f"#### {L['location']}")
    with st.container():
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        wilaya_list = [f"{i:02d} - Wilaya" for i in range(1, 59)] # قائمة الـ 58 ولاية
        sel_w = st.selectbox("WILAYA_ID", wilaya_list)
        st.code(f"SELECTED: {sel_w}\nZONE: CLIMATIC_B", language="bash")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['parois']}")
    with st.container():
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        mat = st.selectbox(L['material'], ["Brique Creuse", "Beton Arme", "Pierre Naturelle"])
        thick = st.number_input(L['thickness'], 5.0, 50.0, 20.0)
        contact = st.radio(L['contact'], [L['exterior'], L['unheated']])
        st.markdown('</div>', unsafe_allow_html=True)

    if st.button(L['calc'], use_container_width=True):
        # حسابات افتراضية للنموذج
        u_val = 0.854 
        target_c = 1.200
        st.divider()
        st.metric(L['result_u'], f"{u_val} W/m2.K")
        st.metric(L['result_c'], f"{target_c} W/m2.K")
        res_color = "#006233" if u_val <= target_c else "#d21034"
        st.markdown(f"<div style='background:{res_color}; color:white; padding:15px; text-align:center; font-weight:bold;'>{L['compliant'] if u_val <= target_c else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_left:
    st.markdown(f"#### {L['map_title']}")
    st.markdown('<div class="map-box">', unsafe_allow_html=True)
    # خريطة قمر صناعي (Satellite)
    m = folium.Map(location=[36.7, 3.0], zoom_start=14, 
                   tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}', 
                   attr='Google Satellite')
    folium_static(m, width=800, height=500)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['dimensions']}")
    with st.container():
        st.markdown('<div class="content-card">', unsafe_allow_html=True)
        d_col1, d_col2, d_col3 = st.columns(3)
        d_col1.number_input("H (m)", 1.0, 50.0, 3.0)
        d_col2.number_input("W (m)", 1.0, 100.0, 15.0)
        d_col3.number_input("L (m)", 1.0, 100.0, 20.0)
        st.markdown('</div>', unsafe_allow_html=True)
