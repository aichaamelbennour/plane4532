import streamlit as st
import json
import os

# --- إعدادات الصفحة ---
st.set_page_config(
    page_title="DTR Thermal Pro | DZ",
    page_icon="🇩🇿",
    layout="wide"
)

# --- دالة تحميل البيانات ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

wilayas_data = load_data('data_communes_algeria.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
def switch_lang(): st.session_state.lang = 'fr' if st.session_state.lang == 'ar' else 'ar'

texts = {
    'ar': {
        'title': "محلل الأداء الحراري للمباني",
        'subtitle': "وفق المعايير الجزائرية DTR C 3.2/4",
        'lang_btn': "Version Française",
        'input_sec': "📋 مدخلات المشروع",
        'wilaya': "الولاية / المدينة",
        'material': "مادة البناء",
        'thickness': "السمك الإجمالي (cm)",
        'contact': "ظروف المحيط",
        'calc_btn': "إجراء الحسابات",
        'results': "📈 نتائج التحليل",
        'compliant': "مطابق للمعايير ✅",
        'non_compliant': "غير مطابق ❌",
        'u_val': "معامل الانتقال (U)",
        'limit': "الحد المسموح (c)"
    },
    'fr': {
        'title': "Analyseur de Performance Thermique",
        'subtitle': "Normes Algériennes DTR C 3.2/4",
        'lang_btn': "النسخة العربية",
        'input_sec': "📋 Données du Projet",
        'wilaya': "Wilaya / Commune",
        'material': "Matériau",
        'thickness': "Épaisseur (cm)",
        'contact': "Environnement",
        'calc_btn': "Calculer",
        'results': "📈 Résultats",
        'compliant': "Conforme ✅",
        'non_compliant': "Non Conforme ❌",
        'u_val': "Coeff. U",
        'limit': "Limite (c)"
    }
}
L = texts[st.session_state.lang]

# --- CSS متطور لمعالجة الوضع الليلي والألوان ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&display=swap');
    
    * {{ font-family: 'Tajawal', sans-serif; }}

    /* حاوية العنوان الرئيسية */
    .header-container {{
        background: linear-gradient(90deg, #006233 0%, #00914d 100%);
        color: white !important;
        padding: 2rem;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 2rem;
        border-bottom: 6px solid #d21034;
    }}

    /* إصلاح ألوان النصوص لتظهر في الوضعين */
    .stMarkdown, .stText, p, h3, h2, h1 {{
        color: inherit;
    }}

    /* تحسين شكل البطاقات */
    div[data-testid="stMetric"] {{
        background-color: rgba(128, 128, 128, 0.1);
        border: 1px solid rgba(128, 128, 128, 0.2);
        border-radius: 10px;
        padding: 15px;
    }}

    /* الأزرار */
    .stButton>button {{
        width: 100%;
        background-color: #006233 !important;
        color: white !important;
        font-weight: bold !important;
        border: none;
        height: 3em;
    }}
    .stButton>button:hover {{
        background-color: #d21034 !important;
    }}
    </style>

    <div class="header-container">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

# --- الواجهة ---
with st.sidebar:
    st.button(L['lang_btn'], on_click=switch_lang)
    st.divider()
    st.markdown("### 🇩🇿 CNERIB System")

# تنظيم المدخلات في بطاقة واحدة كبيرة
with st.container():
    st.subheader(L['input_sec'])
    col1, col2, col3 = st.columns(3)

    with col1:
        if wilayas_data:
            w_list = [w['name_ar' if st.session_state.lang == 'ar' else 'name'] for w in wilayas_data['wilayas']]
            sel_w = st.selectbox(L['wilaya'], w_list)
            curr_w = next(w for w in wilayas_data['wilayas'] if w['name' + ('_ar' if st.session_state.lang == 'ar' else '')] == sel_w)
            zone = curr_w.get('thermal_zone_winter', 'A')

    with col2:
        if materials_data:
            m_list = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_list)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)

    with col3:
        thick = st.number_input(L['thickness'], 5, 100, 20)

# زر الحساب
if st.button(L['calc_btn']):
    st.markdown(f"### {L['results']}")
    
    # منطق الحساب
    cond = curr_m['conductivite_thermique_W_mC']
    u_val = 1 / ((thick/100)/cond + 0.17)
    
    # جلب المرجع
    target_c = 1.2
    if verification_data:
        target_c = verification_data.get('c_parois_verticales', {}).get('logement_individuel', {}).get(zone, 1.2)

    # عرض النتائج
    res1, res2, res3 = st.columns(3)
    
    is_ok = u_val <= target_c
    status_text = L['compliant'] if is_ok else L['non_compliant']
    status_color = "#006233" if is_ok else "#d21034"

    res1.metric(L['u_val'], f"{u_val:.3f}")
    res2.metric(L['limit'], f"{target_c}")
    
    st.markdown(f"""
        <div style="background-color: {status_color}; color: white; padding: 25px; border-radius: 12px; text-align: center; font-size: 24px; font-weight: bold; margin-top: 10px;">
            {status_text}
        </div>
    """, unsafe_allow_html=True)

    # تفاصيل إضافية
    with st.expander("Show Detailed Data / عرض البيانات التفصيلية"):
        st.write(f"**الولاية:** {sel_w} | **المنطقة:** {zone}")
        st.write(f"**المادة:** {sel_m} | **الناقلية:** {cond} W/m.K")
