import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- Page Settings ---
st.set_page_config(page_title="DTR Thermal Pro | CNERIB", page_icon="🇩🇿", layout="wide")

# --- Data Loading ---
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
    for z_file, z_name in [('communes_zone_A.json', 'A'), ('communes_zone_A1.json', 'A1'), 
                           ('communes_zone_B.json', 'B'), ('communes_zone_C.json', 'C')]:
        data = load_data(z_file)
        if data:
            for item in data:
                if 'id' in item: zone_map[item['id']] = z_name
    for w in wilayas:
        w['thermal_zone_winter'] = zone_map.get(w['id'], w.get('thermal_zone_winter', 'A'))
    return wilayas

wilayas_list = get_comprehensive_wilayas()
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- Language Management ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني DTR",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'location': "الموقع والمنطقة المناخية",
        'parois': "خصائص الجدار",
        'material': "المادة الأساسية",
        'thickness': "السمك (cm)",
        'contact': "نوع التلامس",
        'calc': "إجراء التحليل التقني",
        'result_u': "معامل الانتقال U",
        'result_c': "الحد المرجعي c",
        'compliant': "✅ مطابق للمواصفات",
        'non_compliant': "⚠️ غير مطابق - يحتاج عزل",
        'exterior': "تلامس خارجي مباشر",
        'unheated': "فضاء غير مدفأ",
        'map_title': "الموقع الجغرافي (Microsoft Satellite)",
        'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique DTR",
        'subtitle': "République Algérienne Démocratique et Populaire - CNERIB",
        'location': "Localisation & Zone Climatique",
        'parois': "Caractéristiques de la Paroi",
        'material': "Matériau Principal",
        'thickness': "Épaisseur (cm)",
        'contact': "Type de Contact",
        'calc': "Lancer l'Analyse",
        'result_u': "Coefficient U",
        'result_c': "Limite de Référence c",
        'compliant': "✅ Conforme aux Normes",
        'non_compliant': "⚠️ Non Conforme - Isolation requise",
        'exterior': "Contact Extérieur",
        'unheated': "Local non chauffé",
        'map_title': "Localisation (Vue Satellite)",
        'dir': 'ltr'
    },
    'en': {
        'title': "DTR Thermal Analyzer",
        'subtitle': "People's Democratic Republic of Algeria - CNERIB",
        'location': "Location & Climate Zone",
        'parois': "Wall Characteristics",
        'material': "Primary Material",
        'thickness': "Thickness (cm)",
        'contact': "Contact Type",
        'calc': "Run Technical Analysis",
        'result_u': "U-Coefficient",
        'result_c': "Reference Limit c",
        'compliant': "✅ Compliant",
        'non_compliant': "⚠️ Non-Compliant - Insulation Required",
        'exterior': "Direct Exterior Contact",
        'unheated': "Unheated Space",
        'map_title': "Geographical View (Microsoft Satellite)",
        'dir': 'ltr'
    }
}

# --- Sidebar for Settings ---
with st.sidebar:
    st.markdown("### ⚙️ Settings / الإعدادات")
    lang_option = st.selectbox("Language / اللغة", ["العربية", "Français", "English"], 
                               index=0 if st.session_state.lang == 'ar' else 1 if st.session_state.lang == 'fr' else 2)
    st.session_state.lang = 'ar' if lang_option == "العربية" else 'fr' if lang_option == "Français" else 'en'

L = texts[st.session_state.lang]

# --- Professional CSS ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&family=Roboto:wght@400;700&display=swap');
    
    .stApp {{
        direction: {L['dir']};
        background-color: #f8fafc;
    }}
    
    .main-header {{
        background: linear-gradient(90deg, #006233 0%, #004d28 100%);
        color: white;
        padding: 40px;
        border-radius: 20px;
        text-align: center;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        border-bottom: 8px solid #d21034;
        margin-bottom: 30px;
    }}
    
    .stMetric {{
        background: white;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        border: 1px solid #e2e8f0;
    }}
    
    .zone-info {{
        background: white;
        padding: 20px;
        border-radius: 15px;
        border-right: { '8px solid #006233' if L['dir'] == 'rtl' else 'none' };
        border-left: { '8px solid #006233' if L['dir'] == 'ltr' else 'none' };
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-bottom: 20px;
    }}
    </style>
    
    <div class="main-header">
        <h1 style='font-family: "Cairo", sans-serif; margin:0;'>{L['title']}</h1>
        <p style='font-size: 1.1rem; opacity: 0.9;'>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- Main Logic ---
col_sidebar, col_main = st.columns([1, 1.8], gap="large")

with col_sidebar:
    st.markdown(f"### 📍 {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang == 'ar' else 'name']}" for w in wilayas_list]
            sel_w_name = st.selectbox("Wilaya", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w_name)
            
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            
            st.markdown(f"""
                <div class="zone-info">
                    <strong>Wilaya:</strong> {curr_w['name_ar' if st.session_state.lang == 'ar' else 'name']}<br>
                    <strong>Climate Zone:</strong> <span style='color:#d21034; font-size:1.5rem; font-weight:bold;'>{zone}</span>
                </div>
            """, unsafe_allow_html=True)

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
        # الحسابات التقنية
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        
        target_c = 1.2
        if verification_data and 'c_parois_verticales' in verification_data:
            ref = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref.get(zone, ref.get(zone[0], 1.2))

        st.divider()
        c1, c2 = st.columns(2)
        c1.metric(L['result_u'], f"{u_val:.3f}")
        c2.metric(L['result_c'], f"{target_c}")
        
        is_ok = u_val <= target_c
        status_color = "#006233" if is_ok else "#d21034"
        st.markdown(f"""
            <div style='background:{status_color}; color:white; padding:25px; border-radius:15px; 
            text-align:center; font-size:22px; font-weight:bold; margin-top:15px;'>
                {L['compliant'] if is_ok else L['non_compliant']}
            </div>
        """, unsafe_allow_html=True)

with col_main:
    st.markdown(f"### 🌍 {L['map_title']}")
    # استخدام خريطة الأقمار الصناعية (Microsoft/Esri)
    m = folium.Map(
        location=[lat, lon], 
        zoom_start=11, 
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri, Microsoft Bing'
    )
    folium.Marker(
        [lat, lon], 
        popup=f"Zone {zone}", 
        icon=folium.Icon(color='red', icon='home')
    ).add_to(m)
    
    folium_static(m, width=800, height=500)
    
    # حقل إضافي للأبعاد بشكل عصري
    st.markdown(f"### 📏 Dimensions")
    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        c1.number_input("Height (m)", 1.0, 50.0, 3.0)
        c2.number_input("Width (m)", 1.0, 100.0, 5.0)
        c3.number_input("Area (m²)", 1.0, 5000.0, 15.0)
