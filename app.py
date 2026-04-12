import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro v2", page_icon="🇩🇿", layout="wide")

# --- دالة تصنيف المناطق الحرارية (تصحيح الخطأ السابق) ---
def get_algeria_thermal_zone(wilaya_id):
    # تصنيف بناءً على DTR C 3.2 (A: ساحلي، B: هضاب، C: أطلس، D: صحراء)
    wilaya_id = int(wilaya_id)
    zones = {
        'A': [6, 15, 16, 18, 21, 23, 31, 35, 46], # الجزائر، بجاية، وهران...
        'B': [1, 2, 5, 9, 10, 13, 19, 20, 22, 25, 26, 29, 43, 48], # باتنة، سطيف...
        'C': [3, 4, 7, 12, 14, 17, 24, 28, 34, 38], # الأغواط، الجلفة...
        'D': [8, 11, 30, 32, 33, 37, 39, 40, 41, 42, 45, 47] # ورقلة، أدرار...
    }
    for zone, ids in zones.items():
        if wilaya_id in ids: return zone
    return 'B' # القيمة الافتراضية في حال عدم التصنيف

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "نظام التحليل الحراري للمباني",
        'subtitle': "وحدة المطابقة التقنية DTR C 3.2/4 - الجزائر",
        'location': "البيانات الجغرافية",
        'parois': "خصائص الغلاف",
        'dimensions': "أبعاد الهيكل",
        'material': "المادة الإنشائية",
        'thickness': "السمك (cm)",
        'contact': "محيط التلامس",
        'calc': "بدء التحليل",
        'result_u': "معامل U",
        'result_c': "المعيار C",
        'compliant': "الحالة: مطابق",
        'non_compliant': "الحالة: غير مطابق",
        'exterior': "تلامس خارجي",
        'unheated': "فضاء داخلي",
        'map_title': "الموقع (قمر صناعي)"
    },
    'fr': {
        'title': "Système d'Analyse Thermique",
        'subtitle': "Conformité DTR C 3.2/4 - Algérie",
        'location': "Données Géographiques",
        'parois': "Propriétés de l'Enveloppe",
        'dimensions': "Dimensions Structurelles",
        'material': "Matériau",
        'thickness': "Épaisseur (cm)",
        'contact': "Type de Contact",
        'calc': "Lancer l'Analyse",
        'result_u': "Coeff. U",
        'result_c': "Référence C",
        'compliant': "Statut: Conforme",
        'non_compliant': "Statut: Non Conforme",
        'exterior': "Contact Extérieur",
        'unheated': "Espace non chauffé",
        'map_title': "Vue Satellite"
    },
    'en': {
        'title': "Thermal Analysis System",
        'subtitle': "DTR C 3.2/4 Compliance - Algeria",
        'location': "Geographical Data",
        'parois': "Wall Properties",
        'dimensions': "Structural Dimensions",
        'material': "Material",
        'thickness': "Thickness (cm)",
        'contact': "Contact Type",
        'calc': "Run Analysis",
        'result_u': "U-Value",
        'result_c': "Threshold C",
        'compliant': "Status: Compliant",
        'non_compliant': "Status: Non-Compliant",
        'exterior': "Exterior Contact",
        'unheated': "Unheated Space",
        'map_title': "Satellite View"
    }
}
L = texts[st.session_state.lang]

# --- تصميم CSS ليلي بألوان علم الجزائر ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@400;700&display=swap');
    
    .stApp {{
        background-color: #0d1117;
        color: #e6edf3;
    }}
    .header-box {{
        background: linear-gradient(135deg, #006233 0%, #004d28 100%);
        border-bottom: 4px solid #d21034;
        padding: 25px;
        border-radius: 0 0 20px 20px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    }}
    .modern-card {{
        background: #161b22;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #30363d;
        margin-bottom: 20px;
    }}
    .stButton>button {{
        background-color: #d21034 !important;
        color: white !important;
        border: none !important;
        font-weight: bold !important;
        width: 100%;
    }}
    .stButton>button:hover {{
        background-color: #a50d29 !important;
    }}
    label {{ color: #ffffff !important; font-weight: bold !important; }}
    </style>
    
    <div class="header-box">
        <h1 style="color:white; margin:0;">{L['title']}</h1>
        <p style="color:#ffffff; opacity:0.8;">{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- شريط التحكم (اللغات) ---
with st.sidebar:
    st.markdown("### Language / لغة / Langue")
    if st.button("العربية"): st.session_state.lang = 'ar'; st.rerun()
    if st.button("Français"): st.session_state.lang = 'fr'; st.rerun()
    if st.button("English"): st.session_state.lang = 'en'; st.rerun()
    st.divider()
    st.image("https://upload.wikimedia.org/wikipedia/commons/7/77/Flag_of_Algeria.svg", width=100)

# --- توزيع الواجهة ---
col_map, col_inputs = st.columns([1.5, 1], gap="large")

with col_inputs:
    st.markdown(f"#### {L['location']}")
    with st.container():
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)
        # قائمة الولايات (58 ولاية)
        wilaya_options = [f"{i:02d}" for i in range(1, 59)]
        sel_w_id = st.selectbox("Wilaya Code", wilaya_options)
        
        # تصحيح المنطقة الحرارية فورياً
        zone = get_algeria_thermal_zone(sel_w_id)
        st.success(f"Thermal Zone: {zone}")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['parois']}")
    with st.container():
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)
        mat = st.selectbox(L['material'], ["Brique Creuse (0.45)", "Béton (1.15)", "Pierre (1.40)"])
        lambda_val = 0.45 if "Brique" in mat else (1.15 if "Béton" in mat else 1.40)
        thick = st.number_input(L['thickness'], 5.0, 50.0, 20.0)
        contact = st.radio(L['contact'], [L['exterior'], L['unheated']])
        rsi_rse = 0.17 if contact == L['exterior'] else 0.22
        st.markdown('</div>', unsafe_allow_html=True)

    if st.button(L['calc']):
        u_val = 1 / ((thick/100)/lambda_val + rsi_rse)
        target_c = {"A": 1.1, "B": 1.2, "C": 1.3, "D": 1.5}.get(zone, 1.2)
        
        st.divider()
        st.metric(L['result_u'], f"{u_val:.3f} W/m²K")
        st.metric(L['result_c'], f"{target_c} W/m²K")
        
        is_ok = u_val <= target_c
        res_color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{res_color}; color:white; padding:15px; border-radius:8px; text-align:center; font-weight:bold;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"#### {L['map_title']}")
    st.markdown('<div class="modern-card" style="padding:10px;">', unsafe_allow_html=True)
    # خريطة ليلية متفاعلة
    m = folium.Map(location=[36.7, 3.0], zoom_start=6, tiles='CartoDB dark_matter')
    folium_static(m, width=750, height=450)
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown(f"#### {L['dimensions']}")
    with st.container():
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        c1.number_input("H (m)", 1.0, 50.0, 3.0)
        c2.number_input("W (m)", 1.0, 100.0, 10.0)
        c3.number_input("L (m)", 1.0, 100.0, 15.0)
        st.markdown('</div>', unsafe_allow_html=True)
