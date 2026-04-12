import streamlit as st
import json
import os
import pandas as pd

# --- إعدادات الصفحة ---
st.set_page_config(
    page_title="DTR Thermal Analyzer",
    page_icon="🌡️",
    layout="wide"
)

# --- دالة تحميل البيانات ---
def load_data(file_name):
    try:
        if os.path.exists(file_name):
            with open(file_name, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        st.error(f"Error loading {file_name}: {e}")
    return None

# تحميل الملفات
wilayas_data = load_data('data_communes_algeria.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- إدارة اللغات ---
if 'lang' not in st.session_state:
    st.session_state.lang = 'ar'

def switch_lang():
    st.session_state.lang = 'fr' if st.session_state.lang == 'ar' else 'ar'

texts = {
    'ar': {
        'title': "نظام العزل الحراري DTR C 3.2/4",
        'lang_btn': "Version Française",
        'step1': "1️⃣ الموقع والولاية",
        'step2': "2️⃣ أبعاد المبنى",
        'step3': "3️⃣ مادة الجدار",
        'calc_btn': "حساب النتائج",
        'compliant': "مطابق ✅",
        'non_compliant': "غير مطابق ❌",
        'target': "الحد المرجعي (c)",
        'current_u': "المعامل المحسوب (U)"
    },
    'fr': {
        'title': "Analyseur Thermique DTR C 3.2/4",
        'lang_btn': "النسخة العربية",
        'step1': "1️⃣ Localisation",
        'step2': "2️⃣ Dimensions",
        'step3': "3️⃣ Matériaux",
        'calc_btn': "Calculer",
        'compliant': "Conforme ✅",
        'non_compliant': "Non Conforme ❌",
        'target': "Référence (c)",
        'current_u': "Valeur (U)"
    }
}
L = texts[st.session_state.lang]

# --- الواجهة ---
st.title(L['title'])
st.sidebar.button(L['lang_btn'], on_click=switch_lang)

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader(L['step1'])
    if wilayas_data:
        w_names = [w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_data['wilayas']]
        selected_w = st.selectbox("Wilaya", w_names)
        current_w = next(w for w in wilayas_data['wilayas'] if w['name' + ('_ar' if st.session_state.lang == 'ar' else '')] == selected_w)
        zone = current_w.get('thermal_zone_winter', 'A')

with col2:
    st.subheader(L['step2'])
    thick = st.slider("Thickness / السمك (cm)", 5, 50, 20)
    
with col3:
    st.subheader(L['step3'])
    if materials_data:
        m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
        selected_m = st.selectbox("Material", m_names)
        current_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == selected_m)

if st.button(L['calc_btn'], type="primary", use_container_width=True):
    # الحساب التقني
    cond = current_m['conductivite_thermique_W_mC']
    r_val = (thick / 100) / cond
    u_val = 1 / (r_val + 0.17)
    
    # تصحيح الخطأ: جلب القيمة المرجعية بحذر
    target_c = 1.2 # قيمة افتراضية
    if verification_data and 'c_parois_verticales' in verification_data:
        ref_table = verification_data['c_parois_verticales'].get('logement_individuel', {})
        # محاولة إيجاد المنطقة (B قد تكون B1 أو B2 في الجدول)
        target_c = ref_table.get(zone, ref_table.get(zone[0], 1.2))

    # عرض النتائج
    res1, res2, res3 = st.columns(3)
    res1.metric(L['current_u'], f"{u_val:.3f}")
    res2.metric(L['target'], f"{target_c}")
    
    is_ok = u_val <= target_c
    res3.metric("Status", L['compliant'] if is_ok else L['non_compliant'])
    
    if not is_ok:
        st.warning("⚠️ السمك الحالي غير كافٍ لتحقيق معايير العزل في هذه المنطقة.")
