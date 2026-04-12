import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- 1. دالة تحميل ودمج البيانات ---
def load_comprehensive_data():
    def read_json(path):
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None

    # تحميل القائمة الأساسية
    base_data = read_json('data_communes_algeria.json')
    if not base_data:
        st.error("ملف data_communes_algeria.json غير موجود!")
        return []

    wilayas = base_data.get('wilayas', [])
    
    # بناء قاعدة بيانات للمناطق الحرارية من الملفات المنفصلة
    id_to_zone_map = {}
    zone_files = {
        'communes_zone_A.json': 'A',
        'communes_zone_A1.json': 'A1',
        'communes_zone_B.json': 'B',
        'communes_zone_C.json': 'C',
        'communes_zone_Inconnue.json': 'Unknown'
    }
    
    for file_name, zone_label in zone_files.items():
        data = read_json(file_name)
        if data:
            for item in data:
                if 'id' in item:
                    id_to_zone_map[item['id']] = zone_label

    # دمج المناطق في القائمة الرئيسية
    for w in wilayas:
        wid = w.get('id')
        # إذا وجدنا المنطقة في الملفات المرفوعة نحدثها، وإلا نتركها كما هي
        if wid in id_to_zone_map:
            w['thermal_zone_winter'] = id_to_zone_map[wid]
        
        # تصحيح تلقائي للولايات الجديدة (أكبر من 48) لضمان عدم بقائها في A
        if wid > 48 and w.get('thermal_zone_winter') in ['A', 'Unknown', None]:
            w['thermal_zone_winter'] = 'C' # افتراضي للمناطق الجنوبية/الصحراوية

    return wilayas

# --- 2. إعداد واجهة المستخدم ---
st.set_page_config(page_title="DTR Thermal Analyzer", layout="wide")

# تحميل البيانات التقنية
wilayas_list = load_comprehensive_data()
materials = json.load(open('dtr_materiaux.json', 'r', encoding='utf-8')) if os.path.exists('dtr_materiaux.json') else None
verification = json.load(open('dtr_verification.json', 'r', encoding='utf-8')) if os.path.exists('dtr_verification.json') else None

st.title("🇩🇿 المحلل الحراري للمباني (النسخة المحدثة 69 ولاية)")

col_map, col_ctrl = st.columns([1.5, 1])

with col_ctrl:
    st.subheader("المدخلات التقنية")
    
    if wilayas_list:
        # ترتيب الولايات حسب الرقم
        wilayas_list = sorted(wilayas_list, key=lambda x: x['id'])
        options = [f"{str(w['id']).zfill(2)} - {w['name_ar']}" for w in wilayas_list]
        
        selected = st.selectbox("اختر الولاية", options)
        
        # استخراج ID الولاية المختار لتجنب NameError
        curr_id = int(selected.split(' - ')[0])
        curr_wilaya = next(w for w in wilayas_list if w['id'] == curr_id)
        
        zone = curr_wilaya.get('thermal_zone_winter', 'A')
        st.success(f"المنطقة الحرارية الحالية: {zone}")

        if materials:
            m_list = [m['nom'] for m in materials['materiaux_homogenes']]
            sel_m = st.selectbox("نوع المادة", m_list)
            thickness = st.number_input("السمك (cm)", 1.0, 100.0, 20.0)
            
            if st.button("تحليل المطابقة"):
                m_data = next(m for m in materials['materiaux_homogenes'] if m['nom'] == sel_m)
                # حساب معامل الانتقال الحراري U
                # R = e/lambda + Rsi + Rse (0.17 هو مجموع المقاومات السطحية)
                u_val = 1 / ((thickness/100)/m_data['conductivite_thermique_W_mC'] + 0.17)
                
                # جلب القيمة المرجعية (Target)
                ref = verification['c_parois_verticales']['logement_individuel']
                target = ref.get(zone, 1.2) # افتراضي 1.2 إذا لم توجد المنطقة
                
                st.metric("معامل U المحسوب", f"{u_val:.3f}")
                st.metric("الحد الأقصى المسموح (DTR)", f"{target}")
                
                if u_val <= target:
                    st.balloons()
                    st.info("النتيجة: مطابق للمعايير ✅")
                else:
                    st.error("النتيجة: غير مطابق ❌ (يجب زيادة العزل)")

with col_map:
    st.subheader("الموقع الجغرافي (رؤية فضائية)")
    lat = curr_wilaya.get('latitude', 28.0)
    lon = curr_wilaya.get('longitude', 2.0)
    
    # إنشاء الخريطة بنمط القمر الصناعي
    m = folium.Map(
        location=[lat, lon], 
        zoom_start=9,
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri Satellite'
    )
    
    folium.Marker(
        [lat, lon],
        popup=f"{curr_wilaya['name_ar']} - Zone {zone}",
        icon=folium.Icon(color='red')
    ).add_to(m)
    
    folium_static(m, width=700, height=500)
