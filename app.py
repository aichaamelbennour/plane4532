import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", page_icon="🇩🇿", layout="wide")

# --- دالة تحميل البيانات ---
def load_data(file_name):
    if os.path.exists(file_name):
        with open(file_name, 'r', encoding='utf-8') as f:
            try: return json.load(f)
            except: return None
    return None

# --- دالة تصحيح الإحداثيات مع ضمان النوع الرقمي (Float) ---
def smart_fix_coords(lat, lon):
    try:
        # التأكد من تحويل القيم إلى أرقام عشرية
        v1 = float(lat)
        v2 = float(lon)
        
        # في الجزائر: Latitude بين 18 و 38
        if 18 <= v2 <= 38 and not (18 <= v1 <= 38):
            return v2, v1
        return v1, v2
    except (ValueError, TypeError):
        return 36.7525, 3.0420 # العاصمة كقيمة افتراضية رقمية

# تحميل البيانات (نفس المنطق السابق)
wilayas_list = []
base_data = load_data('data_communes_algeria.json')
if base_data: wilayas_list = base_data.get('wilayas', [])

all_communes = load_data('communes_enriched.json')
materials_data = load_data('dtr_materiaux.json')
verification_data = load_data('dtr_verification.json')

# إدارة اللغات
if 'lang' not in st.session_state: st.session_state.lang = 'ar'
texts = {
    'ar': {'title': "المحلل الحراري DTR", 'location': "الموقع", 'map': "خريطة جوجل", 'dir': 'rtl'},
    'fr': {'title': "Analyseur DTR", 'location': "Localisation", 'map': "Google Maps", 'dir': 'ltr'}
}
L = texts.get(st.session_state.lang, texts['ar'])

# التصميم CSS
st.markdown(f"""
    <style>
    .header-box {{ background: linear-gradient(90deg, #1e3d2b, #2e7d32); color: white; padding: 20px; text-align: center; border-radius: 10px; }}
    </style>
    <div class="header-box"><h1>{L['title']}</h1></div>
""", unsafe_allow_html=True)

col_map, col_inputs = st.columns([1.3, 1], gap="medium")

with col_inputs:
    st.subheader(L['location'])
    # تعيين قيم ابتدائية رقمية
    lat_val, lon_val = 36.7525, 3.0420
    
    if wilayas_list:
        w_names = {str(w['id']).zfill(2): w['name_ar'] for w in wilayas_list}
        sel_id = st.selectbox("الولاية", list(w_names.keys()), format_func=lambda x: f"{x}-{w_names[x]}")
        curr_w = next(w for w in wilayas_list if str(w['id']).zfill(2) == sel_id)
        lat_val, lon_val = curr_w.get('latitude', lat_val), curr_w.get('longitude', lon_val)

        if all_communes:
            rel_c = [c for c in all_communes if str(c['wilaya_id']).zfill(2) == sel_id]
            if rel_c:
                sel_c = st.selectbox("البلدية", rel_c, format_func=lambda x: x['ar_name'])
                lat_val, lon_val = sel_c.get('latitude', lat_val), sel_c.get('longitude', lon_val)

with col_map:
    st.subheader(L['map'])
    
    # تصحيح الإحداثيات وضمان أنها أرقام Float
    final_lat, final_lon = smart_fix_coords(lat_val, lon_val)
    
    # بناء الخريطة
    m = folium.Map(
        location=[final_lat, final_lon], 
        zoom_start=15, 
        tiles="https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}", 
        attr='Google'
    )
    folium.Marker([final_lat, final_lon], icon=folium.Icon(color='red')).add_to(m)
    
    # الحل الجذري للـ TypeError:
    # استخدام مفتاح بسيط جداً يعتمد على أرقام صحيحة لمنع الأخطاء في التسمية
    safe_key = f"map-{int(final_lat*100)}-{int(final_lon*100)}"
    
    try:
        folium_static(m, width=700, height=480, key=safe_key)
    except Exception as e:
        st.error("خطأ في تحميل الخريطة، يرجى تحديث الصفحة")
