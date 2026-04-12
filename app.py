import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro v2.0", page_icon="🇩🇿", layout="wide")

# --- قائمة الولايات الشاملة (حتى 69) ---
WILAYAS_NAMES = {
    "01": "أدرار", "02": "الشلف", "03": "الأغواط", "04": "أم البواقي", "05": "باتنة", "06": "بجاية", "07": "بسكرة", "08": "بشار", "09": "البليدة", "10": "البويرة",
    "11": "تمنراست", "12": "تبسة", "13": "تلمسان", "14": "تيارت", "15": "تيزي وزو", "16": "الجزائر", "17": "الجلفة", "18": "جيجل", "19": "سطيف", "20": "سعيدة",
    "21": "سكيكدة", "22": "سيدي بلعباس", "23": "عنابة", "24": "قالمة", "25": "قسنطينة", "26": "المدية", "27": "مستغانم", "28": "المسيلة", "29": "معسكر", "30": "ورقلة",
    "31": "وهران", "32": "البيض", "33": "إليزي", "34": "برج بوعريريج", "35": "بومرداس", "36": "الطارف", "37": "تندوف", "38": "تيسمسيلت", "39": "الوادي", "40": "خنشلة",
    "41": "سوق أهراس", "42": "تيبازة", "43": "ميلة", "44": "عين الدفلى", "45": "النعامة", "46": "عين تموشنت", "47": "غرداية", "48": "غليزان", "49": "تيميمون", "50": "برج باجي مختار",
    "51": "أولاد جلال", "52": "بني عباس", "53": "عين صالح", "54": "عين قزام", "55": "تقرت", "56": "جانت", "57": "المغير", "58": "المنيعة",
    "59": "وادي نشو", "60": "المنيعة الجديدة", "69": "الأبيض سيدي الشيخ" # إضافة الولايات الجديدة حسب ملفك
}

# --- تحميل البيانات ---
@st.cache_data
def load_data():
    if os.path.exists('communes_enriched.json'):
        with open('communes_enriched.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

communes = load_data()

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
L_DIR = 'rtl' if st.session_state.lang == 'ar' else 'ltr'
L_FONT = 'Tajawal' if st.session_state.lang == 'ar' else 'Roboto'

# --- تصميم CSS متطور ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@400;700&family=Roboto:wght@400;700&display=swap');
    
    .main {{ direction: {L_DIR}; background-color: #0d1117; font-family: '{L_FONT}', sans-serif; }}
    
    /* الهيدر الاحترافي */
    .header-box {{
        background: linear-gradient(135deg, #006233 0%, #004d28 100%);
        padding: 35px; border-radius: 20px; text-align: center;
        margin-bottom: 30px; border-bottom: 6px solid #d21034;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5); color: white;
    }}
    
    /* تحسين شكل البطاقات */
    div[data-testid="stVerticalBlock"] > div:has(div.stMarkdown) {{
        background: #161b22; border: 1px solid #30363d;
        border-radius: 15px; padding: 25px; margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }}

    /* الأزرار */
    .stButton>button {{
        background: linear-gradient(90deg, #d21034 0%, #8b0a1d 100%) !important;
        color: white !important; font-weight: bold !important;
        border-radius: 12px !important; padding: 12px 25px !important;
        border: none !important; width: 100%; transition: 0.3s ease;
    }}
    .stButton>button:hover {{ transform: translateY(-2px); box-shadow: 0 5px 15px rgba(210,16,52,0.4); }}
    </style>
    
    <div class="header-box">
        <h1 style='margin:0; font-size: 2.2rem;'>نظام التحليل الحراري للمباني DTR</h1>
        <p style='opacity: 0.9;'>الجمهورية الجزائرية الديمقراطية الشعبية - CNERIB</p>
    </div>
""", unsafe_allow_html=True)

# --- الواجهة الرئيسية ---
col_side, col_map = st.columns([1, 1.5], gap="large")

with col_side:
    st.markdown("### 📍 الموقع والتقسيم")
    with st.container():
        # استخراج الولايات المتوفرة فعلياً في الملف
        available_w_ids = sorted(list(set([c['wilaya_id'] for c in communes])), key=int)
        
        # عرض القائمة بأسماء الولايات بدلاً من الأرقام
        sel_w_id = st.selectbox(
            "الولاية", 
            options=available_w_ids, 
            format_func=lambda x: WILAYAS_NAMES.get(str(x).zfill(2), f"ولاية {x}")
        )
        
        # تصفية بلديات الولاية المختارة
        relevant_c = [c for c in communes if str(c['wilaya_id']) == str(sel_w_id)]
        c_names = [c['ar_name'] for c in relevant_c]
        sel_c_name = st.selectbox("البلدية", c_names)
        
        # جلب بيانات البلدية
        target = next(c for c in relevant_c if c['ar_name'] == sel_c_name)
        
        # تصنيف المنطقة الحرارية (تبسيط هندسي)
        zone = "A" if int(sel_w_id) in [16, 31, 23, 6, 15, 18, 21, 35, 42] else "C" if int(sel_w_id) > 30 else "B"
        
        st.info(f"المنطقة المناخية: Zone {zone} | الارتفاع: {target['elevation']} م")

    st.markdown("### 🧱 المعايير التقنية")
    with st.container():
        st.selectbox("نوع المادة الأساسية", ["آجر مجوف 15سم", "خرسانة مسلحة", "حجر محلي", "خشب"])
        st.slider("سمك الجدار (سم)", 5, 50, 25)
        
        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        c1.number_input("H (m)", 1.0, 50.0, 3.2)
        c2.number_input("W (m)", 1.0, 100.0, 10.0)
        c3.number_input("L (m)", 1.0, 100.0, 15.0)

with col_map:
    st.markdown("### 🛰️ رؤية الموقع (القمر الصناعي)")
    
    # تصحيح الإحداثيات (في حال كانت مقلوبة في الملف)
    raw_lat, raw_lon = float(target['latitude']), float(target['longitude'])
    # الجزائر بين خطي عرض 18 و 38
    if not (18 < raw_lat < 38): 
        lat, lon = raw_lon, raw_lat
    else:
        lat, lon = raw_lat, raw_lon

    # رسم الخريطة
    m = folium.Map(location=[lat, lon], zoom_start=14, 
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                   attr='Esri Satellite')
    folium.Marker([lat, lon], popup=target['ar_name'], icon=folium.Icon(color='red', icon='info-sign')).add_to(m)
    
    folium_static(m, width=800, height=520)

    if st.button("بدء عملية التحليل الحراري"):
        st.success(f"تم اعتماد بيانات بلدية {sel_c_name} بارتفاع {target['elevation']}م.")
