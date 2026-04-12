import streamlit as st
import json
import os
import pandas as pd

# --- Page Settings ---
st.set_page_config(page_title="DTR Thermal Pro", page_icon="🇩🇿", layout="wide")

# --- Data Loading Function ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

# Load Files
wilayas_data = load_data('data_communes_algeria.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')
coeffs_data = load_data('dtr_coefficients.json')

# --- Language Management ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

def set_lang(lang_code):
    st.session_state.lang = lang_code

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB",
        'location': "الموقع والظروف المناخية",
        'parois': "خصائص الجدار (الغلاف المادي)",
        'dimensions': "أبعاد الهيكل",
        'material': "المادة الأساسية",
        'thickness': "سمك المادة (cm)",
        'contact': "نوع التلامس",
        'building_type': "نوع المبنى",
        'indiv': "سكن فردي",
        'collect': "سكن جماعي / مكاتب",
        'calc': "إجراء التحليل التقني",
        'result_u': "معامل الانتقال (U)",
        'result_c': "الحد المرجعي للمنطقة (c)",
        'compliant': "مطابق للمواصفات",
        'non_compliant': "غير مطابق - يحتاج عزل",
        'exterior': "تلامس خارجي مباشر",
        'unheated': "تلامس مع فضاء غير مدفأ",
        'details': "تفاصيل الحساب ونتائج المنطقة"
    },
    'fr': {
        'title': "Analyseur Thermique (DTR C 3.2/4)",
        'subtitle': "République Algérienne Démocratique et Populaire - CNERIB",
        'location': "Localisation & Climat",
        'parois': "Caractéristiques de la Paroi",
        'dimensions': "Dimensions",
        'material': "Matériau Principal",
        'thickness': "Épaisseur (cm)",
        'contact': "Type de Contact",
        'building_type': "Type de Bâtiment",
        'indiv': "Logement individuel",
        'collect': "Collectif / Bureaux",
        'calc': "Lancer l'Analyse",
        'result_u': "Coeff. U",
        'result_c': "Limite de Zone (c)",
        'compliant': "Conforme aux Normes",
        'non_compliant': "Non Conforme - Isolation requise",
        'exterior': "Contact extérieur",
        'unheated': "Local non chauffé",
        'details': "Détails et résultats par zone"
    },
    'en': {
        'title': "Building Thermal Analyzer (DTR C 3.2/4)",
        'subtitle': "People's Democratic Republic of Algeria - CNERIB",
        'location': "Location & Climate",
        'parois': "Wall Characteristics",
        'dimensions': "Structure Dimensions",
        'material': "Primary Material",
        'thickness': "Thickness (cm)",
        'contact': "Contact Type",
        'building_type': "Building Type",
        'indiv': "Individual Housing",
        'collect': "Collective / Offices",
        'calc': "Run Technical Analysis",
        'result_u': "U-Value",
        'result_c': "Zone Limit (c)",
        'compliant': "Compliant with Standards",
        'non_compliant': "Non-Compliant - Insulation Needed",
        'exterior': "Direct exterior contact",
        'unheated': "Unheated space contact",
        'details': "Calculation details & zone results"
    }
}
L = texts[st.session_state.lang]

# --- CSS Customization ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
    * {{ font-family: 'Tajawal', sans-serif; }}
    .header-box {{
        background: linear-gradient(90deg, #006233 0%, #008542 100%);
        color: white !important;
        padding: 30px;
        border-radius: 15px;
        text-align: center;
        border-bottom: 6px solid #d21034;
        margin-bottom: 25px;
    }}
    .header-box h1 {{ color: white !important; margin: 0; }}
    .header-box p {{ color: #eeeeee !important; margin: 5px 0 0 0; opacity: 0.9; }}
    .stButton>button {{
        background-color: #006233 !important;
        color: white !important;
        border-radius: 10px !important;
        border: none !important;
        padding: 10px 20px !important;
        font-weight: bold !important;
    }}
    .stButton>button:hover {{ background-color: #d21034 !important; }}
    </style>
    <div class="header-box">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.write("Language / اللغة")
    c1, c2, c3 = st.columns(3)
    with c1: st.button("AR", on_click=set_lang, args=('ar',), use_container_width=True)
    with c2: st.button("FR", on_click=set_lang, args=('fr',), use_container_width=True)
    with c3: st.button("EN", on_click=set_lang, args=('en',), use_container_width=True)
    st.divider()
    st.caption("DTR C 3.2/4 Edition 2016")

# --- UI Layout ---
col1, col2 = st.columns([1, 2], gap="medium")

with col1:
    st.markdown(f"### {L['location']}")
    with st.container(border=True):
        if wilayas_data:
            w_names = [w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_data['wilayas']]
            sel_w = st.selectbox("Wilaya", w_names)
            curr_w = next(w for w in wilayas_data['wilayas'] if w['name' + ('_ar' if st.session_state.lang == 'ar' else '')] == sel_w)
            
            # تحديد المنطقة المناخية
            zone = curr_w.get('thermal_zone_winter', 'A')
            alt = curr_w.get('elevation', 0)
            
            st.info(f"Zone: **{zone}** | Elevation: **{alt}m**")
            
            # نوع المبنى (يؤثر على تصنيف C)
            b_type = st.radio(L['building_type'], [L['indiv'], L['collect']])
            b_key = 'logement_individuel' if b_type == L['indiv'] else 'collectif_bureaux'

    st.markdown(f"### {L['dimensions']}")
    with st.container(border=True):
        height = st.number_input("H (m)", 1.0, 50.0, 3.0)
        width = st.number_input("W (m)", 1.0, 100.0, 5.0)

with col2:
    st.markdown(f"### {L['parois']}")
    with st.container(border=True):
        c_left, c_right = st.columns(2)
        with c_left:
            if materials_data:
                m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
                sel_m = st.selectbox(L['material'], m_names)
                curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
                thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
        
        with c_right:
            contact_type = st.radio(L['contact'], [L['exterior'], L['unheated']])
            rsi_rse = 0.17 if contact_type == L['exterior'] else 0.22
            st.caption(f"Rsi+Rse = {rsi_rse}")

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(L['calc'], use_container_width=True):
        # 1. الحساب الحراري
        lambda_val = curr_m['conductivite_thermique_W_mC']
        r_material = (thick / 100) / lambda_val
        u_total = 1 / (r_material + rsi_rse)
        
        # 2. جلب الحد المرجعي بناءً على المنطقة ونوع المبنى
        target_c = 1.2 # قيمة افتراضية
        if verification_data and 'c_parois_verticales' in verification_data:
            ref_dict = verification_data['c_parois_verticales'].get(b_key, {})
            # محاولة جلب القيمة بدقة (مثلاً B1 أو B)
            target_c = ref_dict.get(zone, ref_dict.get(zone[0], 1.2))

        # 3. النتائج
        st.divider()
        res_col1, res_col2 = st.columns(2)
        with res_col1:
            st.metric(L['result_u'], f"{u_total:.3f}")
        with res_col2:
            st.metric(L['result_c'], f"{target_c}")
        
        is_ok = u_total <= target_c
        status_color = "#006233" if is_ok else "#d21034"
        
        st.markdown(f"""
            <div style="background-color: {status_color}; color: white; padding: 25px; border-radius: 12px; text-align: center; font-size: 24px; font-weight: bold;">
                {L['compliant'] if is_ok else L['non_compliant']}
            </div>
        """, unsafe_allow_html=True)

        with st.expander(f"{L['details']}"):
            st.write(f"Climate Zone: {zone}")
            st.write(f"Building Class: {b_key}")
            st.write(f"Calculated Resistance (R): {r_material:.4f} m2.C/W")
            st.write(f"Material Conductivity (lambda): {lambda_val} W/m.C")
