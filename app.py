import streamlit as st
import json
import os
import pandas as pd

# --- إعدادات الصفحة والجمالية ---
st.set_page_config(
    page_title="DTR Thermal Analyzer",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- دالة تحميل البيانات ---
def load_data(file_name):
    try:
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

# تحميل الملفات الأساسية
wilayas_data = load_data('data_communes_algeria.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- إدارة اللغات ---
if 'lang' not in st.session_state:
    st.session_state.lang = 'ar'

def switch_lang():
    st.session_state.lang = 'fr' if st.session_state.lang == 'ar' else 'ar'

# النصوص المترجمة
content = {
    'ar': {
        'title': "نظام العزل الحراري DTR C 3.2/4",
        'lang_btn': "Version Française",
        'step1': "1️⃣ اختيار الموقع والمنطقة",
        'step2': "2️⃣ أبعاد المبنى",
        'step3': "3️⃣ خصائص الجدران (الغلاف)",
        'wilaya': "الولاية",
        'height': "الارتفاع الإجمالي (م)",
        'width': "العرض (م)",
        'length': "الطول (م)",
        'material': "مادة البناء الأساسية",
        'calc_btn': "بدء الحساب والتحقق",
        'res_title': "نتائج التحقق الحراري",
        'zone': "المنطقة الحرارية",
        'status': "حالة المطابقة",
        'compliant': "مطابق للمواصفات ✅",
        'non_compliant': "غير مطابق (يحتاج عزل إضافي) ❌",
        'desc': "هذا النظام يقوم بحساب انتقال الحرارة بناءً على معايير CNERIB الجزائرية."
    },
    'fr': {
        'title': "Analyseur Thermique DTR C 3.2/4",
        'lang_btn': "النسخة العربية",
        'step1': "1️⃣ Localisation & Zone",
        'step2': "2️⃣ Dimensions du Bâtiment",
        'step3': "3️⃣ Caractéristiques des Parois",
        'wilaya': "Wilaya",
        'height': "Hauteur Totale (m)",
        'width': "Largeur (m)",
        'length': "Longueur (m)",
        'material': "Matériau de construction",
        'calc_btn': "Calculer & Vérifier",
        'res_title': "Résultats de l'Analyse",
        'zone': "Zone Thermique",
        'status': "Conformité",
        'compliant': "Conforme ✅",
        'non_compliant': "Non Conforme ❌",
        'desc': "Ce système calcule les déperditions selon les normes du CNERIB Algérie."
    }
}

L = content[st.session_state.lang]

# --- التصميم المخصص (CSS) ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
    * {{
        font-family: 'Tajawal', sans-serif;
        direction: {"rtl" if st.session_state.lang == 'ar' else "ltr"};
        text-align: {"right" if st.session_state.lang == 'ar' else "left"};
    }}
    .stMetric {{
        background-color: rgba(151, 166, 195, 0.1);
        padding: 15px;
        border-radius: 10px;
        border-left: 5px solid #007bff;
    }}
    </style>
""", unsafe_allow_html=True)

# --- واجهة المستخدم ---
with st.sidebar:
    st.button(L['lang_btn'], on_click=switch_lang)
    st.image("https://cdn-icons-png.flaticon.com/512/869/869869.png", width=100)
    st.markdown(f"### {L['step1']}")
    
    if wilayas_data:
        w_list = [w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_data['wilayas']]
        selected_w = st.selectbox(L['wilaya'], w_list)
        # جلب بيانات الولاية المختارة
        current_wilaya = next(item for item in wilayas_data['wilayas'] if item['name' + ('_ar' if st.session_state.lang == 'ar' else '')] == selected_w)
    
    st.markdown("---")
    st.caption(L['desc'])

st.title(L['title'])

col1, col2 = st.columns(2)

with col1:
    st.subheader(L['step2'])
    h = st.number_input(L['height'], 1.0, 50.0, 3.0)
    w = st.number_input(L['width'], 1.0, 100.0, 10.0)
    l = st.number_input(L['length'], 1.0, 100.0, 15.0)

with col2:
    st.subheader(L['step3'])
    if materials_data:
        m_list = [m['nom'] for m in materials_data['materiaux_homogenes']]
        selected_m = st.selectbox(L['material'], m_list)
        current_material = next(item for item in materials_data['materiaux_homogenes'] if item['nom'] == selected_m)
        
        thick = st.slider("Épaisseur / السمك (cm)", 5, 50, 20)
        
# --- الحسابات المنطقية ---
if st.button(L['calc_btn'], type="primary", use_container_width=True):
    st.divider()
    st.header(L['res_title'])
    
    # 1. حساب معامل U التجريبي (بشكل مبسط من ملف المواد)
    cond = current_material['conductivite_thermique_W_mC']
    R_material = (thick / 100) / cond
    U_val = 1 / (R_material + 0.17) # 0.17 هو مجموع Rsi + Rse الافتراضي
    
    # 2. تحديد المنطقة الحرارية (من ملفاتنا)
    # ملاحظة: الملفات المرفقة تحدد المنطقة مثل A, B, C
    zone = current_wilaya.get('thermal_zone_winter', 'A')
    
    # 3. جلب القيم المرجعية (من dtr_verification.json)
    # لنفترض أننا نقارن بجدار رأسي للسكن الفردي
    target_a = 1.2 # قيمة افتراضية في حال فشل التحميل
    if verification_data:
        target_a = verification_data['parois_verticales']['c_parois_verticales']['logement_individuel'].get(zone, 1.2)

    # عرض النتائج
    m1, m2, m3 = st.columns(3)
    with m1:
        st.metric(L['zone'], zone)
    with m2:
        st.metric("U-Value (W/m².°C)", f"{U_val:.3f}")
    with m3:
        is_ok = U_val <= target_a
        st.metric(L['status'], L['compliant'] if is_ok else L['non_compliant'])

    # رسم توضيحي بسيط للغلاف الجوي
    st.info(f"الارتفاع المسجل لهذه الولاية: {current_wilaya.get('elevation', 0)} متر عن سطح البحر.")

    # عرض جدول تفصيلي للمواد المستخدمة
    with st.expander("Détails Techniques / تفاصيل تقنية"):
        df = pd.DataFrame([current_material])
        st.table(df[['nom', 'conductivite_thermique_W_mC', 'capacite_thermique_J_kgC']])

# إضافة الوضع الليلي يتم تلقائياً بواسطة Streamlit بناءً على إعدادات المتصفح
