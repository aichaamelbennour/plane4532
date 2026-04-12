import streamlit as st
import json
import os
import pandas as pd

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", page_icon="🇩🇿", layout="wide")

# --- دالة تحميل البيانات ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

# تحميل الملفات
wilayas_data = load_data('data_communes_algeria.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')
coeffs_data = load_data('dtr_coefficients.json')

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
def switch_lang(): st.session_state.lang = 'fr' if st.session_state.lang == 'ar' else 'ar'

texts = {
    'ar': {
        'title': "المحلل الحراري للمباني (DTR C 3.2/4)",
        'lang_btn': "Version Française",
        'location': "📍 الموقع والظروف المناخية",
        'parois': "🧱 خصائص الجدار (الغلاف المادي)",
        'dimensions': "📏 أبعاد الغرفة / المبنى",
        'material': "المادة الأساسية",
        'thickness': "سمك المادة (cm)",
        'contact': "نوع التلامس",
        'calc': "تحليل المطابقة التقنية",
        'result_u': "معامل الانتقال الحراري الكلي (U)",
        'result_c': "الحد المرجعي المسموح (c)",
        'compliant': "✅ مطابق للمواصفات",
        'non_compliant': "❌ غير مطابق - يحتاج عزل",
        'exterior': "تلامس خارجي مباشر",
        'unheated': "تلامس مع فضاء غير مدفأ"
    },
    'fr': {
        'title': "Analyseur Thermique Bâtiment (DTR C 3.2/4)",
        'lang_btn': "النسخة العربية",
        'location': "📍 Localisation & Climat",
        'parois': "🧱 Caractéristiques de la Paroi",
        'dimensions': "📏 Dimensions",
        'material': "Matériau Principal",
        'thickness': "Épaisseur (cm)",
        'contact': "Type de Contact",
        'calc': "Lancer l'Analyse Technique",
        'result_u': "Coeff. de Transmission (U)",
        'result_c': "Limite de Référence (c)",
        'compliant': "✅ Conforme aux Normes",
        'non_compliant': "❌ Non Conforme",
        'exterior': "Contact extérieur direct",
        'unheated': "Local non chauffé"
    }
}
L = texts[st.session_state.lang]

# --- التصميم البصري ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
    * {{ font-family: 'Tajawal', sans-serif; direction: {"rtl" if st.session_state.lang == 'ar' else "ltr"}; }}
    .stApp {{ background-color: #ffffff; }}
    .header-box {{ background-color: #006233; color: white; padding: 25px; border-radius: 15px; text-align: center; border-bottom: 8px solid #d21034; margin-bottom: 20px; }}
    .metric-card {{ background: #f1f3f6; border-right: 5px solid #006233; padding: 15px; border-radius: 10px; }}
    </style>
    <div class="header-box"><h1>{L['title']}</h1><p>الجمهورية الجزائرية الديمقراطية الشعبية</p></div>
""", unsafe_allow_html=True)

# --- المدخلات ---
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader(L['location'])
    if wilayas_data:
        w_names = [w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_data['wilayas']]
        sel_w = st.selectbox("Wilaya", w_names)
        curr_w = next(w for w in wilayas_data['wilayas'] if w['name' + ('_ar' if st.session_state.lang == 'ar' else '')] == sel_w)
        zone = curr_w.get('thermal_zone_winter', 'A')
        alt = curr_w.get('elevation', 0)
        st.info(f"المنطقة: {zone} | الارتفاع: {alt}م")

    st.subheader(L['dimensions'])
    height = st.number_input("H (m)", 1.0, 50.0, 3.0)
    width = st.number_input("W (m)", 1.0, 100.0, 5.0)

with col2:
    st.subheader(L['parois'])
    c_left, c_right = st.columns(2)
    
    with c_left:
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
    
    with c_right:
        contact_type = st.radio(L['contact'], [L['exterior'], L['unheated']])
        # معاملات التبادل السطحي من dtr_coefficients.json
        rsi_rse = 0.17 if contact_type == L['exterior'] else 0.22

    st.markdown("---")
    if st.button(L['calc'], use_container_width=True):
        # 1. حساب المقاومة الحرارية (R)
        lambda_val = curr_m['conductivite_thermique_W_mC']
        r_material = (thick / 100) / lambda_val
        u_total = 1 / (r_material + rsi_rse)
        
        # 2. جلب المرجع (c) من dtr_verification.json
        target_c = 1.2 # افتراضي
        if verification_data and 'c_parois_verticales' in verification_data:
            ref_dict = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref_dict.get(zone, 1.2)

        # 3. عرض النتائج
        res_col1, res_col2 = st.columns(2)
        with res_col1:
            st.metric(L['result_u'], f"{u_total:.3f} W/m².°C")
        with res_col2:
            st.metric(L['result_c'], f"{target_c} W/m².°C")
        
        is_ok = u_total <= target_c
        status_color = "#006233" if is_ok else "#d21034"
        st.markdown(f"""
            <div style="background-color: {status_color}; color: white; padding: 20px; border-radius: 10px; text-align: center; font-size: 22px; font-weight: bold;">
                {L['compliant'] if is_ok else L['non_compliant']}
            </div>
        """, unsafe_allow_html=True)

# الجانب السفلي (Footer)
st.sidebar.button(L['lang_btn'], on_click=switch_lang, use_container_width=True)
