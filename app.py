import streamlit as st
import json
import os

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", page_icon="🇩🇿", layout="wide")

# --- دالة تحميل البيانات ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except:
                return None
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

# تحميل ملفات البيانات
wilayas_list = get_comprehensive_wilayas()
all_communes = load_data('communes_enriched.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- إدارة اللغات (تصحيح الفرنسية وتفعيل الإنجليزية) ---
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
        'summary': "نتائج التحليل الحراري", 'dir': 'rtl'
    },
    'fr': {
        'title': "Analyseur Thermique des Bâtiments (DTR C 3.2/4)",
        'subtitle': "République Algérienne Démocratique et Populaire - CNERIB",
        'location': "Localisation et Climat",
        'wilaya': "Wilaya", 'commune': "Commune",
        'parois': "Caractéristiques de la Paroi",
        'dimensions': "Dimensions du bâtiment", 'material': "Matériau Principal",
        'thickness': "Épaisseur (cm)", 'contact': "Type de Contact",
        'calc': "Calculer", 'result_u': "Coeff. U",
        'result_c': "Limite (c)", 'compliant': "Conforme",
        'non_compliant': "Non Conforme",
        'exterior': "Contact extérieur", 'unheated': "Local non chauffé",
        'summary': "Résultats de l'Analyse", 'dir': 'ltr'
    },
    'en': {
        'title': "Building Thermal Analyzer (DTR C 3.2/4)",
        'subtitle': "People's Democratic Republic of Algeria - CNERIB",
        'location': "Location and Climate",
        'wilaya': "Wilaya", 'commune': "Commune",
        'parois': "Wall Characteristics",
        'dimensions': "Building Dimensions", 'material': "Main Material",
        'thickness': "Thickness (cm)", 'contact': "Contact Type",
        'calc': "Calculate", 'result_u': "U-Value",
        'result_c': "Limit (c)", 'compliant': "Compliant",
        'non_compliant': "Non-Compliant",
        'exterior': "Exterior contact", 'unheated': "Unheated space",
        'summary': "Analysis Results", 'dir': 'ltr'
    }
}

with st.sidebar:
    st.title("Settings / الإعدادات")
    lang_choice = st.selectbox("Language", options=["العربية", "Français", "English"])
    if lang_choice == "العربية": st.session_state.lang = 'ar'
    elif lang_choice == "Français": st.session_state.lang = 'fr'
    else: st.session_state.lang = 'en'

L = texts[st.session_state.lang]

# --- التصميم CSS ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    .main {{ direction: {L['dir']}; }}
    * {{ font-family: 'Cairo', sans-serif; }}
    .header-box {{
        background: linear-gradient(90deg, #1e3d2b 0%, #2e7d32 100%);
        color: white; padding: 25px; border-radius: 12px;
        text-align: center; border-bottom: 5px solid #d32f2f; margin-bottom: 30px;
    }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

col_inputs, col_results = st.columns([1, 1], gap="large")

with col_inputs:
    st.markdown(f"### {L['location']}")
    with st.container(border=True):
        if wilayas_list:
            w_options = {str(w['id']).zfill(2): w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_list}
            sel_w_id = st.selectbox(L['wilaya'], options=list(w_options.keys()), format_func=lambda x: f"{x} - {w_options[x]}")
            curr_w = next(w for w in wilayas_list if str(w['id']).zfill(2) == sel_w_id)
            
            elevation = 0
            if all_communes:
                rel_communes = [c for c in all_communes if str(c['wilaya_id']).zfill(2) == sel_w_id or str(c['wilaya_id']) == str(int(sel_w_id))]
                if rel_communes:
                    sel_c = st.selectbox(L['commune'], options=rel_communes, format_func=lambda x: x['ar_name'] if st.session_state.lang == 'ar' else x['name'])
                    elevation = sel_c.get('elevation', curr_w.get('elevation', 0))
                else:
                    elevation = curr_w.get('elevation', 0)
            
            zone = curr_w.get('thermal_zone_winter', 'A')
            st.info(f"Zone: {zone} | Alt: {elevation}m")

    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 15.0)
            contact_type = st.radio(L['contact'], [L['exterior'], L['unheated']])
            rsi_rse = 0.17 if contact_type == L['exterior'] else 0.22

with col_results:
    st.markdown(f"### {L['summary']}")
    
    # الحساب الحراري
    u_val = 1 / ((thick/100)/curr_m['conductivite_thermique_W_mC'] + rsi_rse)
    ref_table = verification_data.get('c_parois_verticales', {}).get('logement_individuel', {}) if verification_data else {}
    target_c = ref_table.get(zone, 1.2)
    
    is_ok = u_val <= target_c
    status_color = "#2e7d32" if is_ok else "#d32f2f"

    with st.container(border=True):
        st.write(f"{L['material']}: **{sel_m}**")
        st.write(f"{L['contact']}: **{contact_type}**")
        st.divider()
        
        m1, m2 = st.columns(2)
        m1.metric(label=L['result_u'], value=f"{u_val:.3f}")
        m2.metric(label=L['result_c'], value=f"{target_c}")
        
        st.markdown(f"""
            <div style="background-color:{status_color}; color:white; padding:20px; border-radius:10px; text-align:center; font-size:20px; font-weight:bold; margin-top:15px;">
                {L['compliant'] if is_ok else L['non_compliant']}
            </div>
        """, unsafe_allow_html=True)

    st.markdown(f"### {L['dimensions']}")
    with st.container(border=True):
        c1, c2 = st.columns(2)
        h_val = c1.number_input("H (m)", 1.0, 50.0, 3.0)
        w_val = c2.number_input("W (m)", 1.0, 100.0, 10.0)
        st.write(f"Area: {h_val * w_val:.2f} m²")
