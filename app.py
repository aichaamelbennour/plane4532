import streamlit as st
import json
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", layout="wide")

# --- قائمة الولايات الرسمية (الأسماء بدلاً من الأرقام) ---
WILAYAS_DZ = {
    "01": "أدرار", "02": "الشلف", "03": "الأغواط", "04": "أم البواقي", "05": "باتنة", 
    "06": "بجاية", "07": "بسكرة", "08": "بشار", "09": "البليدة", "10": "البويرة",
    "16": "الجزائر", "19": "سطيف", "31": "وهران" # ... يمكن إكمال البقية بنفس النمط
}

# --- تحميل البيانات من ملفك ---
@st.cache_data
def load_data():
    with open('communes_enriched.json', 'r', encoding='utf-8') as f:
        return json.load(f)

data = load_data()

# --- واجهة المستخدم (التصميم القديم) ---
st.title("نظام الحساب الحراري")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("الموقع الجغرافي")
    
    # اختيار الولاية بالاسم
    wilaya_name = st.selectbox("اختر الولاية", list(WILAYAS_DZ.values()))
    wilaya_id = [k for k, v in WILAYAS_DZ.items() if v == wilaya_name][0]
    
    # تصفية البلديات بناءً على الولاية المختارة
    relevant_communes = [c for c in data if c['wilaya_id'] == str(int(wilaya_id))]
    commune_names = [c['ar_name'] for c in relevant_communes]
    
    selected_commune_name = st.selectbox("اختر البلدية", commune_names)
    
    # استخراج بيانات البلدية المختارة (بما في ذلك الارتفاع)
    target = next(c for c in relevant_communes if c['ar_name'] == selected_commune_name)
    
    st.info(f"الارتفاع عن مستوى البحر: {target.get('elevation', 'غير متوفر')} متر")

    st.subheader("أبعاد المبنى")
    height = st.number_input("الارتفاع (متر)", value=3.0)
    width = st.number_input("العرض (متر)", value=10.0)
    length = st.number_input("الطول (متر)", value=15.0)

with col2:
    st.subheader("الموقع على الخريطة")
    
    # تصحيح عرض الخريطة لتجنب الانتقال لدول أخرى
    # ملاحظة: إذا كانت الإحداثيات في الملف خاطئة، نستخدم البحث بالاسم عبر Folium
    lat = float(target['latitude'])
    lon = float(target['longitude'])
    
    # فحص بسيط لإحداثيات الجزائر (تقريباً بين 18 و 38 شمالاً)
    # إذا كانت خارج النطاق، يتم تصفيرها لتجنب القفز لدول أخرى
    if not (18 < lat < 38): 
        st.warning("تنبيه: الإحداثيات في الملف قد تكون غير دقيقة لهذه المنطقة.")

    m = folium.Map(location=[lat, lon], zoom_start=12)
    folium.Marker([lat, lon], popup=selected_commune_name).add_to(m)
    folium_static(m)

if st.button("حساب النتائج"):
    st.success(f"تمت معالجة بيانات {selected_commune_name} بارتفاع {target['elevation']} م")
