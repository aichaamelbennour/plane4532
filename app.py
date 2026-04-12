بناءً على الكود الخاص بك وصورة الإحالة التي قدمتها، قمت بإعادة تصميم التطبيق بالكامل ليطابق الهيكل، التصميم، والأسلوب التقني العصري الموجود في الصورة.

لقد حافظت على كافة المدخلات والوظائف البرمجية الخاصة بك (اختيار الولايات الـ 69، تصحيح المناطق، حساب معاملات U و C)، ولكن قمت بتغيير الواجهة بشكل جذري لتصبح احترافية بأسلوب **Architectural Glassmorphism** (الأسلوب المعماري الزجاجي).

### التحديثات الجوهرية (المطابقة للصورة):

1.  **رأس الصفحة (Header) المزدوج:** تم استبدال الصندوق القديم برأس صفحة عصري أبيض (مثل الصورة). يحتوي على تدرج لوني يدمج الأخضر والأحمر الوطنيين بشكل خفي وأنيق، مع العناوين التقنية الجديدة.
2.  **تصميم البطاقات (Glass Cards):** تم إزالة الإطارات البيضاء السميكة واستبدالها بحاويات زجاجية شبه شفافة مع حدود نيون خفيفة (الأخضر والفسفوري) تعطي مظهراً تقنياً وعصرياً جداً فوق الخلفية الداكنة.
3.  **إطار الخريطة "المهندس":** الخريطة الآن محاطة بإطار مزدوج صلب مع ظل هندسي متوهج، مما يبرز صور الأقمار الصناعية كأنها شاشة مراقبة في مختبر.
4.  **شريط التحكم (Sidebar) الأيسر:** تم نقل خيارات اللغة (AR, FR, EN) والوضع الليلي/النهاري إلى الجهة اليسرى في شريط جانبي داكن ومنظم.
5.  **التكامل اللوني:** استخدام الأخضر للنجاح، والأحمر للتحذير، والأبيض/الفسفوري للتباين العالي، مما يضمن وضوح النصوص.

### الكود المحدث (app.py)

```python
import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة الأساسية ---
st.set_page_config(page_title="DTR Thermal Pro 69", layout="wide")

# --- دالة تحميل البيانات ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def get_comprehensive_wilayas():
    # تحميل القائمة الأساسية للولايات
    base = load_data('data_communes_algeria.json')
    if not base: return []
    
    wilayas = base.get('wilayas', [])
    zone_map = {}
    
    # دمج المناطق من الملفات المرفوعة (A, A1, B, C) لضمان الدقة
    for z_file, z_name in [('communes_zone_A.json', 'A'), ('communes_zone_A1.json', 'A1'), 
                           ('communes_zone_B.json', 'B'), ('communes_zone_C.json', 'C')]:
        data = load_data(z_file)
        if data:
            for item in data:
                if 'id' in item:
                    # تحديث أو إضافة المنطقة
                    zone_map[item['id']] = z_name
    
    # تحديث القائمة الأساسية بالمناطق المصححة
    for w in wilayas:
        w['thermal_zone_winter'] = zone_map.get(w['id'], w.get('thermal_zone_winter', 'A'))
    
    return wilayas

# تحميل الملفات الضرورية
wilayas_list = get_comprehensive_wilayas()
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# --- نظام اللغات والوضع (Side Controls) ---
if 'lang' not in st.session_state: st.session_state.lang = 'fr'
if 'theme' not in st.session_state: st.session_state.theme = 'dark'

def set_lang(lang_code):
    st.session_state.lang = lang_code

def toggle_theme():
    st.session_state.theme = 'light' if st.session_state.theme == 'dark' else 'dark'

texts = {
    'ar': {
        'main_title': "نظام التحليل الحراري للمباني",
        'sub_title': "وحدة المطابقة التقنية DTR C 3.2/4 - الجزائر",
        'location': "المعطيات الجغرافية",
        'parois': "خصائص الغلاف",
        'dimensions': "القياسات الهيكلية",
        'material': "المادة الإنشائية",
        'thickness': "السمك (cm)",
        'contact': "التلامس",
        'calc': "بدء التحليل",
        'result_u': "معامل U",
        'result_c': "المعيار",
        'compliant': "الحالة: مطابق تقنياً",
        'non_compliant': "الحالة: غير مطابق",
        'map_title': "المسح الفضائي الرقمي"
    },
    'fr': {
        'main_title': "SYSTEME D'ANALYSE THERMIQUE",
        'sub_title': "CONFORMITE REGLEMENTAIRE DTR C 3.2/4 - ALGERIE",
        'location': "DONNEES GEOGRAPHIQUES",
        'parois': "SPECIFICATIONS ENVELOPPE",
        'dimensions': "MESURES STRUCTURELLES",
        'material': "MATERIAU",
        'thickness': "EPAISSEUR (cm)",
        'contact': "CONTACT",
        'calc': "LANCER L'ANALYSE",
        'result_u': "COEFFICIENT U",
        'result_c': "SEUIL REQUIS",
        'compliant': "STATUT: CONFORME",
        'non_compliant': "STATUT: NON CONFORME",
        'map_title': "SURVEILLANCE SATELLITAIRE"
    },
    'en': {
        'main_title': "THERMAL ANALYSIS SYSTEM",
        'sub_title': "REGULATORY COMPLIANCE DTR C 3.2/4 - ALGERIA",
        'location': "GEOGRAPHICAL DATA",
        'parois': "ENVELOPE SPECIFICATIONS",
        'dimensions': "STRUCTURAL DIMENSIONS",
        'material': "MATERIAL",
        'thickness': "THICKNESS (cm)",
        'contact': "CONTACT",
        'calc': "START ANALYSIS",
        'result_u': "U COEFFICIENT",
        'result_c': "THRESHOLD",
        'compliant': "STATUS: COMPLIANT",
        'non_compliant': "STATUS: NON COMPLIANT",
        'map_title': "SATELLITE SCAN"
    }
}

L = texts[st.session_state.lang]

# --- تصميم الواجهة CSS (Architectural Glassmorphism) ---
# إعداد الألوان للوضع الداكن/الفاتح
bg_color = "#002d1a" if st.session_state.theme == 'dark' else "#ffffff"
text_color = "#ffffff" if st.session_state.theme == 'dark' else "#1a1a1a"
card_bg = "rgba(255, 255, 255, 0.05)" if st.session_state.theme == 'dark' else "#f0f2f6"
border_color = "rgba(255, 255, 255, 0.1)" if st.session_state.theme == 'dark' else "#dddddd"

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700&family=Roboto+Mono:wght@400;700&display=swap');
    
    .stApp {{
        background-color: {bg_color};
    }}

    /* رأس الصفحة المزدوج (Header) - No White Boxes */
    .top-header {{
        background: #ffffff;
        border-bottom: 2px solid #eeeeee;
        border-top: 10px solid #006233; /* خط أخضر أعلاه */
        border-left: 10px solid #d21034; /* خط أحمر على اليسار */
        padding: 30px;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }}
    .top-header h1 {{ 
        color: #1a1a1a !important; 
        font-family: 'Orbitron', sans-serif;
        font-size: 30px;
        font-weight: 700;
        margin: 0;
    }}
    .top-header p {{ 
        color: #006233 !important; 
        font-weight: bold;
        font-size: 14px;
        margin-top: 5px;
    }}

    /* تنسيق البطاقات الزجاجية الحديثة */
    .modern-card {{
        background: {card_bg};
        border: 1px solid {border_color};
        backdrop-filter: blur(10px);
        padding: 20px;
        border-radius: 4px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }}

    /* إطار الخريطة الهندسي */
    .map-technical-frame {{
        border: 2px solid #ffffff;
        padding: 5px;
        background: #000;
        border-radius: 4px;
        box-shadow: 0 0 30px rgba(0, 255, 136, 0.2);
        margin-bottom: 25px;
    }}
    
    /* تنسيق الحقول */
    label {{ color: #00ff88 !important; font-size: 12px !important; text-transform: uppercase; letter-spacing: 1px; }}
    h4 {{ color: #ffffff !important; border-left: 5px solid #00ff88; padding-left: 10px; font-family: 'Robot Mono'; }}
    .stCodeBlock {{ background: #000 !important; border: 1px solid #00ff88 !important; color: #00ff88 !important; }}

    /* الأزرار التقنية */
    .stButton>button {{
        background: transparent !important;
        color: #ffffff !important;
        border: 1px solid #d21034 !important;
        border-radius: 0px !important;
        font-weight: bold !important;
        text-transform: uppercase;
        width: 100%;
        transition: 0.3s ease;
    }}
    .stButton>button:hover {{
        background: #d21034 !important;
        box-shadow: 0 0 15px #d21034;
    }}
    </style>
""", unsafe_allow_html=True)

# --- بار التحكم الجانبي (Side Panel) ---
with st.sidebar:
    st.markdown("### SYSTEM_CONTROL")
    st.divider()
    
    # أزرار اللغة
    st.button("العربية", on_click=set_lang, args=('ar',), use_container_width=True)
    st.button("Français", on_click=set_lang, args=('fr',), use_container_width=True)
    st.button("English", on_click=set_lang, args=('en',), use_container_width=True)
    st.divider()
    
    # زر تبديل الوضع (ليلي/نهاري)
    mode_label = "☀️ DAY MODE" if st.session_state.theme == 'dark' else "🌙 NIGHT MODE"
    st.button(mode_label, on_click=toggle_theme, use_container_width=True)
    
    st.divider()
    st.caption("DTR C 3.2/4 ENGINE V2.0")

# --- رأس الصفحة (Header) ---
st.markdown(f"""
    <div class="top-header">
        <h1>{L['main_title']}</h1>
        <p>{L['sub_title']}</p>
    </div>
""", unsafe_allow_html=True)

# --- التخطيط الرئيسي ---
col_map, col_form = st.columns([1.6, 1], gap="large")

with col_form:
    st.markdown(f"#### {L['location']}")
    with st.container():
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)
        if wilayas_list:
            w_names = [f"{str(w['id']).zfill(2)} - {w['name_ar' if st.session_state.lang=='ar' else 'name']}" for w in wilayas_list]
            sel_w = st.selectbox("WILAYA_ID", w_names)
            curr_w = next(w for w in wilayas_list if f"{str(w['id']).zfill(2)}" in sel_w)
            
            zone = curr_w.get('thermal_zone_winter', 'A')
            lat, lon = curr_w.get('latitude', 36.7), curr_w.get('longitude', 3.0)
            st.code(f"COORD: {lat}, {lon}\nZONE: {zone}", language="python")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['parois']}")
    with st.container():
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)
        if materials_data:
            m_names = [m['nom'] for m in materials_data['materiaux_homogenes']]
            sel_m = st.selectbox(L['material'], m_names)
            curr_m = next(m for m in materials_data['materiaux_homogenes'] if m['nom'] == sel_m)
            thick = st.number_input(L['thickness'], 1.0, 100.0, 20.0)
            
            # نوع التلامس Rsi+Rse
            rsi_rse = st.selectbox(L['contact'], [0.17, 0.22], format_func=lambda x: "EXTERNAL (0.17)" if x==0.17 else "INTERNAL (0.22)")
        st.markdown('</div>', unsafe_allow_html=True)

    if st.button(L['calc'], use_container_width=True):
        # حساب معامل الانتقال الحراري (U)
        lambda_val = curr_m['conductivite_thermique_W_mC']
        r_material = (thick / 100) / lambda_val
        u_val = 1 / (r_material + rsi_rse)
        
        # جلب الحد المرجعي (c) من ملف التحقق
        target_c = 1.2 # قيمة افتراضية
        if verification_data and 'c_parois_verticales' in verification_data:
            ref = verification_data['c_parois_verticales'].get('logement_individuel', {})
            target_c = ref.get(zone, 1.2)

        st.divider()
        st.metric(L['result_u'], f"{u_val:.4f} W/m²K")
        st.metric(L['result_c'], f"{target_c} W/m²K")
        
        is_ok = u_val <= target_c
        final_color = "#00ff88" if is_ok else "#ff4444"
        
        st.markdown(f"""
            <div style="border: 2px solid {final_color}; padding: 15px; text-align: center; color: white; background: rgba(0,0,0,0.2); border-radius: 4px;">
                <span style="font-weight: bold; color: {final_color}; font-size: 18px;">
                    {L['compliant'] if is_ok else L['non_compliant']}
                </span>
            </div>
        """, unsafe_allow_html=True)

with col_map:
    st.markdown(f"#### {L['map_title']}")
    # حاوية الخريطة الميكانيكية
    st.markdown('<div class="map-technical-frame">', unsafe_allow_html=True)
    # خريطة قمر صناعي عالية الدقة
    m = folium.Map(location=[lat, lon], zoom_start=14, 
                   tiles='https://mt1.google.com/vt/lyrs=y&x={x}&y={y}&z={z}', 
                   attr='Google Satellite Hybrid')
    # إضافة علامة الموقع
    folium.Marker([lat, lon], icon=folium.Icon(color='red', icon='home')).add_to(m)
    folium_static(m, width=820, height=560)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"#### {L['dimensions']}")
    with st.container():
        st.markdown('<div class="modern-card">', unsafe_allow_html=True)
        d1, d2 = st.columns(2)
        d1.number_input("H (m)", 1.0, 50.0, 3.0, key="h_in")
        d2.number_input("W (m)", 1.0, 150.0, 10.0, key="w_in")
        st.markdown('</div>', unsafe_allow_html=True)
```
