import streamlit as st
import folium
from streamlit_folium import folium_static
import pandas as pd

# --- إعدادات الصفحة الرسمية ---
st.set_page_config(page_title="المحلل الحراري DTR الجزائر", layout="wide")

# --- قاعدة بيانات الولايات والدوائر والبلديات مع التصنيف المناخي ---
# ملاحظة: المناطق في الجزائر مقسمة إلى A (ساحلية)، B (هضاب)، C (شبه صحراوية)، D (صحراوية)
ALGERIA_MAP_DATA = {
    "16 - الجزائر": {
        "zone": "A", "lat": 36.75, "lon": 3.05,
        "dairas": {
            "بوزريعة": ["بوزريعة", "بني مسوس", "دالي إبراهيم", "الأبيار"],
            "سيدي امحمد": ["الجزائر الوسطى", "سيدي امحمد", "المدنية", "المرادية"],
            "الدار البيضاء": ["الدار البيضاء", "باب الزوار", "برج الكيفان"]
        }
    },
    "19 - سطيف": {
        "zone": "B", "lat": 36.19, "lon": 5.41,
        "dairas": {
            "سطيف": ["سطيف", "قجال"],
            "العلمة": ["العلمة", "بلاحي بوعلام", "قلتة زرقاء"],
            "عين أرنات": ["عين أرنات", "عين عباسة"]
        }
    },
    "01 - أدرار": {
        "zone": "D", "lat": 27.88, "lon": -0.27,
        "dairas": {
            "أدرار": ["أدرار", "بودة", "أولاد أحمد تيمي"],
            "فنوغيل": ["فنوغيل", "تامتست", "بنهومان"]
        }
    },
    "31 - وهران": {
        "zone": "A", "lat": 35.69, "lon": -0.63,
        "dairas": {
            "وهران": ["وهران"],
            "بير الجير": ["بير الجير", "حاسي بن عقبة", "حاسي بونيف"]
        }
    }
    # يمكن إضافة باقي الولايات (58 ولاية) بنفس الهيكل
}

# --- إدارة اللغات بدون أيقونات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {
        'title': "نظام التحليل الحراري للمباني (DTR C 3.2/4)",
        'subtitle': "الجمهورية الجزائرية الديمقراطية الشعبية - المركز الوطني للدراسات والبحث المتكامل في البناء",
        'loc_header': "تحديد الموقع الإداري",
        'wilaya': "الولاية", 'daira': "الدائرة", 'commune': "البلدية",
        'zone_info': "المنطقة المناخية (DTR Zone)",
        'map_view': "الموقع الجغرافي (معاينة القمر الصناعي)",
        'dir': 'rtl'
    },
    'fr': {
        'title': "Système d'Analyse Thermique (DTR C 3.2/4)",
        'subtitle': "RÉPUBLIQUE ALGÉRIENNE DÉMOCRATIQUE ET POPULAIRE - CNERIB",
        'loc_header': "Localisation Administrative",
        'wilaya': "Wilaya", 'daira': "Daïra", 'commune': "Commune",
        'zone_info': "Zone Climatique",
        'map_view': "Localisation Géographique (Vue Satellite)",
        'dir': 'ltr'
    }
}

L = texts[st.session_state.lang]

# --- تصميم الواجهة الرسمي ---
st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&display=swap');
    .stApp {{ direction: {L['dir']}; font-family: 'Cairo', sans-serif; }}
    .main-header {{
        background: #006233; color: white; padding: 30px; border-radius: 10px;
        text-align: center; border-bottom: 5px solid #d21034; margin-bottom: 30px;
    }}
    .zone-badge {{
        background: #f1f1f1; color: #006233; padding: 10px; border-radius: 5px;
        font-weight: bold; border-right: 5px solid #006233;
    }}
    </style>
    <div class="main-header">
        <h1>{L['title']}</h1>
        <p>{L['subtitle']}</p>
    </div>
""", unsafe_allow_html=True)

col_map, col_inputs = st.columns([1.4, 1], gap="large")

with col_inputs:
    st.markdown(f"### {L['loc_header']}")
    with st.container(border=True):
        # اختيار الولاية
        wilayas = list(ALGERIA_MAP_DATA.keys())
        sel_wilaya = st.selectbox(L['wilaya'], wilayas)
        
        # اختيار الدائرة بناءً على الولاية
        dairas = list(ALGERIA_MAP_DATA[sel_wilaya]["dairas"].keys())
        sel_daira = st.selectbox(L['daira'], dairas)
        
        # اختيار البلدية بناءً على الدائرة
        communes = ALGERIA_MAP_DATA[sel_wilaya]["dairas"][sel_daira]
        sel_commune = st.selectbox(L['commune'], communes)
        
        # استرجاع البيانات التقنية
        current_zone = ALGERIA_MAP_DATA[sel_wilaya]["zone"]
        base_lat = ALGERIA_MAP_DATA[sel_wilaya]["lat"]
        base_lon = ALGERIA_MAP_DATA[sel_wilaya]["lon"]

        st.markdown(f"""
            <div class="zone-badge">
                {L['zone_info']}: {current_zone}
            </div>
        """, unsafe_allow_html=True)

    # قسم خصائص الجدار (لإكمال التحليل)
    st.markdown("### خصائص العناصر الإنشائية")
    with st.container(border=True):
        st.write("أدخل مواصفات الجدار للتحقق من المطابقة")
        material = st.selectbox("المادة", ["آجر مجوف (Brique)", "خرسانة (Béton)", "حجر (Pierre)"])
        thickness = st.number_input("السمك (سم)", 5, 50, 20)

with col_map:
    st.markdown(f"### {L['map_view']}")
    
    # بناء الخريطة وتوجيهها للبلدية المختارة
    # نستخدم خرائط Esri Satellite للحصول على تفاصيل البناء
    m = folium.Map(
        location=[base_lat, base_lon], 
        zoom_start=13,
        tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri Satellite'
    )
    
    # إضافة علامة الموقع
    folium.Marker(
        [base_lat, base_lon], 
        popup=f"{sel_commune} - Zone {current_zone}",
        tooltip=sel_commune
    ).add_to(m)
    
    folium_static(m, width=800, height=500)
    
    # رابط خارجي إضافي للبلدية
    st.info(f"البلدية: {sel_commune} | الولاية: {sel_wilaya} | المنطقة الحرارية المرجعية: {current_zone}")
