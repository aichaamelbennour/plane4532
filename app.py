import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة والتصميم ---
st.set_page_config(page_title="DTR Thermal Pro", layout="wide")

# --- مصفوفة أسماء الولايات الرسمية (لحل مشكلة الأرقام) ---
WILAYAS_NAMES = {
    "01": "Adrar - أدرار", "02": "Chlef - الشلف", "03": "Laghouat - الأغواط", "04": "Oum El Bouaghi - أم البواقي",
    "05": "Batna - باتنة", "06": "Béjaïa - بجاية", "07": "Biskra - بسكرة", "08": "Béchar - بشار",
    "09": "Blida - البليدة", "10": "Bouira - البويرة", "11": "Tamanrasset - تمنراست", "12": "Tébessa - تبسة",
    "13": "Tlemcen - تلمسان", "14": "Tiaret - تيارت", "15": "Tizi Ouzou - تيزي وزو", "16": "Alger - الجزائر",
    "17": "Djelfa - الجلفة", "18": "Jijel - جيجل", "19": "Sétif - سطيف", "20": "Saïda - سعيدة",
    "21": "Skikda - سكيكدة", "22": "Sidi Bel Abbès - سيدي بلعباس", "23": "Annaba - عنابة", "24": "Guelma - قالمة",
    "25": "Constantine - قسنطينة", "26": "Médéa - المدية", "27": "Mostaganem - مستغانم", "28": "M'Sila - المسيلة",
    "29": "Mascara - معسكر", "30": "Ouargla - ورقلة", "31": "Oran - وهران", "32": "El Bayadh - البيض",
    "33": "Illizi - إليزي", "34": "Bordj Bou Arreridj - برج بوعريريج", "35": "Boumerdès - بومرداس", "36": "El Tarf - الطارف",
    "37": "Tindouf - تندوف", "38": "Tissemsilt - تيسمسيلت", "39": "El Oued - الوادي", "40": "Khenchela - خنشلة",
    "41": "Souk Ahras - سوق أهراس", "42": "Tipaza - تيبازة", "43": "Mila - ميلة", "44": "Aïn Defla - عين الدفلى",
    "45": "Naâma - النعامة", "46": "Aïn Témouchent - عين تموشنت", "47": "Ghardaïa - غرداية", "48": "Relizane - غليزان"
}

# --- تحميل البيانات ---
@st.cache_data
def load_all_data():
    if os.path.exists('communes_enriched.json'):
        with open('communes_enriched.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

data = load_all_data()

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
L = 'ar' if st.session_state.lang == 'ar' else 'fr'

# --- التصميم القديم الاحترافي ---
st.markdown(f"""
    <style>
    .main {{ background-color: #0b120b; color: white; }}
    .header-box {{
        background: linear-gradient(90deg, #006233 0%, #004d28 100%);
        padding: 20px; text-align: center; border-bottom: 5px solid #d21034; border-radius: 10px;
    }}
    </style>
    <div class="header-box">
        <h1>المحلل الحراري للمباني DTR</h1>
        <p>الجمهورية الجزائرية الديمقراطية الشعبية</p>
    </div>
""", unsafe_allow_html=True)

# --- توزيع العناصر ---
col_inputs, col_map = st.columns([1, 1.5], gap="large")

with col_inputs:
    st.subheader("الموقع الجغرافي")
    
    if data:
        # 1. استخراج الولايات المتوفرة في الملف
        available_wilayas_ids = sorted(list(set([c['wilaya_id'] for c in data])), key=int)
        
        # 2. عرض القائمة بأسماء الولايات
        sel_w_id = st.selectbox(
            "اختر الولاية", 
            available_wilayas_ids, 
            format_func=lambda x: WILAYAS_NAMES.get(str(x).zfill(2), f"Wilaya {x}")
        )
        
        # 3. تصفية البلديات بناءً على الولاية المختارة (هنا تم حل مشكلة القائمة)
        filtered_communes = [c for c in data if str(c['wilaya_id']) == str(sel_w_id)]
        
        # 4. عرض البلديات المفلترة فقط
        c_names = [c['ar_name'] for c in filtered_communes]
        sel_c_name = st.selectbox("اختر البلدية", c_names)
        
        # 5. جلب بيانات البلدية والارتفاع
        curr_c = next(c for c in filtered_communes if c['ar_name'] == sel_c_name)
        st.success(f"الارتفاع المعتمد: {curr_c.get('elevation', 0)} متر")
    
    st.subheader("أبعاد الهيكل")
    h = st.number_input("الارتفاع H (m)", 1.0, 50.0, 3.0)
    w = st.number_input("العرض W (m)", 1.0, 100.0, 10.0)
    l = st.number_input("الطول L (m)", 1.0, 100.0, 15.0)

with col_map:
    st.subheader("موقع البلدية على الخريطة")
    
    # --- حل مشكلة الخريطة (تصحيح الإحداثيات) ---
    raw_lat = float(curr_c.get('latitude', 36.7))
    raw_lon = float(curr_c.get('longitude', 3.0))
    
    # منطق التصحيح: إذا كان خط العرض أصغر من خط الطول (حالة شائعة في الملفات الجزائرية المعكوسة)
    # الجزائر تقع بين خطي عرض 18 و 38 شمالاً.
    if raw_lat < 10 or raw_lat > 40:
        final_lat, final_lon = raw_lon, raw_lat
    else:
        final_lat, final_lon = raw_lat, raw_lon

    # إنشاء الخريطة
    m = folium.Map(location=[final_lat, final_lon], zoom_start=11)
    folium.Marker(
        [final_lat, final_lon], 
        popup=f"{sel_c_name} - Elevation: {curr_c.get('elevation')}m",
        icon=folium.Icon(color='red')
    ).add_to(m)
    
    folium_static(m, width=700, height=450)

if st.button("بدء التحليل الحراري", use_container_width=True):
    st.write("جاري معالجة البيانات...")
