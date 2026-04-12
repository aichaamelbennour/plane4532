import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", layout="wide")

# --- دالة تحميل البيانات ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def get_comprehensive_data():
    base = load_data('data_communes_algeria.json')
    if not base: return [], {}
    
    wilayas = base.get('wilayas', [])
    zone_map = {}
    
    # تحميل المناطق الحرارية التفصيلية لكل بلدية
    for z_file, z_name in [('communes_zone_A.json', 'A'), ('communes_zone_A1.json', 'A1'), 
                           ('communes_zone_B.json', 'B'), ('communes_zone_C.json', 'C')]:
        z_data = load_data(z_file)
        if z_data:
            for item in z_data:
                if 'id' in item: zone_map[item['id']] = z_name
    return wilayas, zone_map

# تحميل الملفات الأساسية
wilayas_list, zone_map = get_comprehensive_data()
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'location': "الموقع الجغرافي",
        'wilaya': "الولاية", 'daira': "الدائرة", 'commune': "البلدية",
        'parois': "خصائص الجدار", 'material': "المادة الأساسية",
        'thickness': "سمك المادة (سم)", 'contact': "نوع التلامس",
        'calc': "إجراء التحليل التقني", 'result_u': "معامل الانتقال U",
        'result_c': "الحد المرجعي c", 'compliant': "مطابق للمواصفات",
        'non_compliant': "غير مطابق - يحتاج عزل",
        'exterior': "تلامس خارجي مباشر", 'unheated': "فضاء غير مدفأ",
        'map_title': "الموقع الجغرافي (قمر صناعي)", 'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "République Algérienne Démocratique et Populaire - CNERIB",
        'location': "Localisation", 'wilaya': "Wilaya", 'daira': "Daira", 'commune': "Commune",
        'parois': "Caractéristiques de la Paroi", 'material': "Matériau Principal",
        'thickness': "Epaisseur (cm)", 'contact': "Type de Contact",
        'calc': "Lancer l'Analyse", 'result_u': "Coeff. U", 'result_c': "Limite c",
        'compliant': "Conforme", 'non_compliant': "Non Conforme - Isolation requise",
        'exterior': "Contact extérieur", 'unheated': "Local non chauffé",
        'map_title': "Vue Satellite", 'dir': 'ltr'
    },
    'en': {
        'title': "Thermal Analyzer (DTR C 3.2/4)",
        'subtitle': "People's Democratic Republic of Algeria - CNERIB",
        'location': "Location", 'wilaya': "Wilaya", 'daira': "District", 'commune': "Municipality",
        'parois': "Wall Characteristics", 'material': "Primary Material",
        'thickness': "Thickness (cm)", 'contact': "Contact Type",
        'calc': "Run Analysis", 'result_u': "U-Value", 'result_c': "Limit c",
        'compliant': "Compliant", 'non_compliant': "Non-Compliant - Needs Insulation",
        'exterior': "Exterior Contact", 'unheated': "Unheated Space",
        'map_title': "Satellite View", 'dir': 'ltr'
    }
}

with st.sidebar:
    st.title("Settings")
    lang_choice = st.selectbox("Language", ["العربية", "Français", "English"], 
                               index=0 if st.session_state.lang == 'ar' else 1 if st.session_state.lang == 'fr' else 2)
    st.session_state.lang = 'ar' if lang_choice == "العربية" else 'fr' if lang_choice == "Français" else 'en'

L = texts[st.session_state.lang]

# --- تصميم CSS رسمي ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    .stApp {{ direction: {L['dir']}; font-family: 'Cairo', sans-serif; }}
    .header-box {{
        background: #006233; color: white !important; padding: 25px; border-radius: 15px;
        text-align: center; border-bottom: 6px solid #d21034; margin-bottom: 20px;
    }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- واجهة المستخدم ---
col_map, col_inputs = st.columns([1.3, 1], gap="large")

with col_inputs:
    st.markdown(f"### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            # 1. قائمة الولايات بالكامل (69 ولاية أو حسب ملفك)
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang == 'ar' else 'name']}" for w in wilayas_list]
            sel_w_name = st.selectbox(L['wilaya'], w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w_name)

            # 2. استخراج الدوائر التابعة للولاية المختارة ديناميكياً
            d_key = 'daira_name_ar' if st.session_state.lang == 'ar' else 'daira_name'
            dairas = sorted(list(set([c.get(d_key, "N/A") for c in curr_w.get('communes', [])])))
            sel_daira = st.selectbox(L['daira'], dairas)

            # 3. استخراج البلديات التابعة للدائرة المختارة ديناميكياً
            c_key = 'name_ar' if st.session_state.lang == 'ar' else 'name'
            communes = [c for c in curr_w.get('communes', []) if c.get(d_key) == sel_daira]
            sel_commune_name = st.selectbox(L['commune'], [c.get(c_key, "N/A") for c in communes])
            
            # تحديد البلدية والبيانات الجغرافية
            curr_c_list = [c for c in communes if c.get(c_key) == sel_commune_name]
            curr_c = curr_c_list[0] if curr_c_list else {}
            
            # جلب المنطقة الحرارية للبلدية (دقيق جداً)
            zone = zone_map.get(curr_c.get('id'), curr_w.get('thermal_zone_winter', 'A'))
            lat, lon = curr_c.get('latitude', 36.7), curr_c.get('longitude', 3.0)
            st.info(f"Zone: {zone}")
        else:
            st.error("Error: data_communes_algeria.json not found.")

    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            contact_type = st.radio(L['contact'], [L['exterior'], L['unheated']])
            rsi_rse = 0.17 if contact_type == L['exterior'] else 0.22

    if st.button(L['calc'], use_container_width=True, type="primary"):
        u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
        
        target_c = 1.2
        if verification_data:
            ref = verification_data.get('c_parois_verticales', {}).get('logement_individuel', {})
            target_c = ref.get(zone, 1.2)

        st.divider()
        c1, c2 = st.columns(2)
        c1.metric(L['result_u'], f"{u_val:.3f}")
        c2.metric(L['result_c'], f"{target_c}")
        
        is_ok = u_val <= target_c
        bg_color = "#006233" if is_ok else "#d21034"
        st.markdown(f"<div style='background:{bg_color}; color:white; padding:15px; border-radius:10px; text-align:center;'>{L['compliant'] if is_ok else L['non_compliant']}</div>", unsafe_allow_html=True)

with col_map:
    st.markdown(f"### {L['map_title']}")
    m = folium.Map(location=[lat, lon], zoom_start=12, 
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', 
                   attr='Esri Satellite')
    folium.Marker([lat, lon], popup=sel_commune_name).add_to(m)
    folium_static(m, width=750, height=450)
    
    st.markdown("### Dimensions")
    with st.container(border=True):
        col_h, col_w = st.columns(2)
        col_h.number_input("Height (m)", 1.0, 50.0, 3.0)
        col_w.number_input("Width (m)", 1.0, 100.0, 5.0)
