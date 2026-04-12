import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة الاحترافية ---
st.set_page_config(page_title="DTR Thermal Pro v2.5", layout="wide", page_icon="🏗️")

# --- مصفوفة أسماء الولايات الرسمية (69 ولاية) ---
WILAYAS_DZ = {
    "01": "أدرار", "02": "الشلف", "03": "الأغواط", "04": "أم البواقي", "05": "باتنة", "06": "بجاية", "07": "بسكرة", "08": "بشار", "09": "البليدة", "10": "البويرة",
    "11": "تمنراست", "12": "تبسة", "13": "تلمسان", "14": "تيارت", "15": "تيزي وزو", "16": "الجزائر", "17": "الجلفة", "18": "جيجل", "19": "سطيف", "20": "سعيدة",
    "21": "سكيكدة", "22": "سيدي بلعباس", "23": "عنابة", "24": "قالمة", "25": "قسنطينة", "26": "المدية", "27": "مستغانم", "28": "المسيلة", "29": "معسكر", "30": "ورقلة",
    "31": "وهران", "32": "البيض", "33": "إليزي", "34": "برج بوعريريج", "35": "بومرداس", "36": "الطارف", "37": "تندوف", "38": "تيسمسيلت", "39": "الوادي", "40": "خنشلة",
    "41": "سوق أهراس", "42": "تيبازة", "43": "ميلة", "44": "عين الدفلى", "45": "النعامة", "46": "عين تموشنت", "47": "غرداية", "48": "غليزان", "49": "تيميمون", "50": "برج باجي مختار",
    "51": "أولاد جلال", "52": "بني عباس", "53": "عين صالح", "54": "عين قزام", "55": "تقرت", "56": "جانت", "57": "المغير", "58": "المنيعة", "69": "الأبيض سيدي الشيخ"
}

# --- نظام معالجة البيانات ---
@st.cache_data
def load_engineering_data():
    data = {}
    files = {
        'communes': 'communes_enriched.json',
        'materials': 'dtr_materiaux.json',
        'verification': 'dtr_verification.json'
    }
    for key, filename in files.items():
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                data[key] = json.load(f)
    return data

eng_db = load_engineering_data()

def get_valid_coords(lat, lon):
    """تصحيح ذكي لإحداثيات الجزائر (العرض 18-38، الطول -9-12)"""
    try:
        l1, l2 = float(lat), float(lon)
        if 18 <= l2 <= 38 and -9 <= l1 <= 12: return l2, l1
        return l1, l2
    except: return 36.7, 3.0

# --- التصميم البصري (CSS) ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    * {{ font-family: 'Cairo', sans-serif; }}
    .stApp {{ background-color: #0b0e11; color: #cbd5e0; }}
    .header-card {{
        background: linear-gradient(135deg, #1e4d2b 0%, #0a2e16 100%);
        padding: 30px; border-radius: 20px; text-align: center;
        border-bottom: 5px solid #e53e3e; margin-bottom: 25px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.4);
    }}
    .panel-box {{
        background: #1a202c; border: 1px solid #2d3748;
        padding: 20px; border-radius: 15px; margin-bottom: 20px;
    }}
    .metric-value {{ color: #48bb78; font-size: 24px; font-weight: bold; }}
    </style>
    <div class="header-card">
        <h1 style='color:white; margin:0;'>المنصة الهندسية للتحليل الحراري</h1>
        <p style='color:#a0aec0;'>مطابق للمواصفة التقنية DTR C 3.2/4 - CNERIB</p>
    </div>
""", unsafe_allow_html=True)

# --- الواجهة الرئيسية ---
col_side, col_main = st.columns([1, 1.8], gap="large")

with col_side:
    st.subheader("📍 البيانات المكانية")
    with st.container():
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        all_communes = eng_db.get('communes', [])
        
        # اختيار الولاية
        unique_w_ids = sorted(list(set(c['wilaya_id'] for c in all_communes)), key=int)
        sel_w_id = st.selectbox("الولاية الإدارية", unique_w_ids, 
                               format_func=lambda x: f"{x} - {WILAYAS_DZ.get(str(x).zfill(2), 'ولاية غير معرفة')}")
        
        # اختيار البلدية
        rel_communes = [c for c in all_communes if str(c['wilaya_id']) == str(sel_w_id)]
        sel_commune = st.selectbox("البلدية", rel_communes, format_func=lambda x: x['ar_name'])
        
        # تصحيح الموقع
        lat, lon = get_valid_coords(sel_commune['latitude'], sel_commune['longitude'])
        st.write(f"الارتفاع عن سطح البحر: **{sel_commune['elevation']} م**")
        st.markdown('</div>', unsafe_allow_html=True)

    st.subheader("🧱 الغلاف الحراري (Enveloppe)")
    with st.container():
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        if 'materials' in eng_db:
            mats = eng_db['materials']['materiaux_homogenes']
            target_mat = st.selectbox("مادة البناء", mats, format_func=lambda x: x['nom'])
            thick = st.number_input("سمك الجدار (cm)", 5.0, 60.0, 25.0)
            
            # حسابات هندسية دقيقة
            r_material = (thick/100) / target_mat['conductivite_thermique_W_mC']
            u_final = 1 / (r_material + 0.17) # 0.17 = Rsi + Rse (Horizontal flux)
            
            st.markdown(f"معامل الانتقال الحراري: <span class='metric-value'>{u_final:.3f} W/m²°C</span>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

with col_main:
    st.subheader("🛰️ المعاينة الطبوغرافية")
    # عرض القمر الصناعي لضمان دقة الموقع
    m = folium.Map(location=[lat, lon], zoom_start=15, 
                   tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                   attr='Esri Satellite')
    folium.CircleMarker([lat, lon], radius=10, color='red', fill=True, popup=sel_commune['ar_name']).add_to(m)
    folium_static(m, width=800, height=500)
    
    st.subheader("📐 هندسة الهيكل")
    with st.container():
        st.markdown('<div class="panel-box">', unsafe_allow_html=True)
        c1, c2, c3 = st.columns(3)
        h = c1.number_input("الارتفاع الصافي (م)", 1.0, 50.0, 3.2)
        w = c2.number_input("العرض الكلي (م)", 1.0, 200.0, 15.0)
        l = c3.number_input("الطول الكلي (م)", 1.0, 200.0, 25.0)
        
        surface = (2 * h * w) + (2 * h * l)
        st.write(f"إجمالي مساحة الجدران المعرضة: **{surface:.2f} م²**")
        st.markdown('</div>', unsafe_allow_html=True)

    if st.button("تحميل تقرير المطابقة التقنية"):
        st.info(f"جاري إعداد التقرير الحراري لبلدية {sel_commune['ar_name']}...")
