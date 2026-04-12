import streamlit as st
import json
import folium
from streamlit_folium import folium_static

# --- إعدادات الصفحة ---
st.set_page_config(page_title="DTR Thermal Pro", layout="wide")

# --- قائمة الولايات الرسمية (تخطيط احترافي) ---
WILAYAS_DZ = {
    "01": "أدرار (Adrar)", "02": "الشلف (Chlef)", "03": "الأغواط (Laghouat)", "04": "أم البواقي (Oum El Bouaghi)",
    "05": "باتنة (Batna)", "06": "بجاية (Béjaïa)", "07": "بسكرة (Biskra)", "08": "بشار (Béchar)",
    "09": "البليدة (Blida)", "10": "البويرة (Bouira)", "11": "تمنراست (Tamanrasset)", "12": "تبسة (Tébessa)",
    "13": "تلمسان (Tlemcen)", "14": "تيارت (Tiaret)", "15": "تيزي وزو (Tizi Ouzou)", "16": "الجزائر (Alger)",
    "17": "الجلفة (Djelfa)", "18": "جيجل (Jijel)", "19": "سطيف (Sétif)", "20": "سعيدة (Saïda)",
    "21": "سكيكدة (Skikda)", "22": "سيدي بلعباس (Sidi Bel Abbès)", "23": "عنابة (Annaba)", "24": "قالمة (Guelma)",
    "25": "قسنطينة (Constantine)", "26": "المدية (Médéa)", "27": "مستغانم (Mostaganem)", "28": "المسيلة (M'Sila)",
    "29": "معسكر (Mascara)", "30": "ورقلة (Ouargla)", "31": "وهران (Oran)", "32": "البيض (El Bayadh)",
    "33": "إليزي (Illizi)", "34": "برج بوعريريج (Bordj Bou Arreridj)", "35": "بومرداس (Boumerdès)", "36": "الطارف (El Tarf)",
    "37": "تندوف (Tindouf)", "38": "تيسمسيلت (Tissemsilt)", "39": "الوادي (El Oued)", "40": "خنشلة (Khenchela)",
    "41": "سوق أهراس (Souk Ahras)", "42": "تيبازة (Tipaza)", "43": "ميلة (Mila)", "44": "عين الدفلى (Aïn Defla)",
    "45": "النعامة (Naâma)", "46": "عين تموشنت (Aïn Témouchent)", "47": "غرداية (Ghardaïa)", "48": "غليزان (Relizane)",
    "49": "تيميمون (Timimoun)", "50": "برج باجي مختار (Bordj Badji Mokhtar)", "51": "أولاد جلال (Ouled Djellal)",
    "52": "بني عباس (Béni Abbès)", "53": "عين صالح (In Salah)", "54": "عين قزام (In Guezzam)", "55": "تقرت (Touggourt)",
    "56": "جانت (Djanet)", "57": "المغير (El M'Ghair)", "58": "المنيعة (El Meniaa)"
}

# --- إدارة اللغات ---
if 'lang' not in st.session_state: st.session_state.lang = 'ar'

texts = {
    'ar': {'title': "نظام التحليل الحراري للمباني", 'wilaya': "الولاية", 'commune': "البلدية", 'dims': "أبعاد المبنى (متر)", 'height': "الارتفاع", 'width': "العرض", 'length': "الطول", 'calc': "إجراء الحسابات", 'dir': 'rtl'},
    'fr': {'title': "Système d'Analyse Thermique", 'wilaya': "Wilaya", 'commune': "Commune", 'dims': "Dimensions (m)", 'height': "Hauteur", 'width': "Largeur", 'length': "Longueur", 'calc': "Calculer", 'dir': 'ltr'},
    'en': {'title': "Thermal Analysis System", 'wilaya': "Province", 'commune': "Municipality", 'dims': "Dimensions (m)", 'height': "Height", 'width': "Width", 'length': "Length", 'calc': "Analyze", 'dir': 'ltr'}
}
T = texts[st.session_state.lang]

# --- تصميم واجهة احترافية (CSS) ---
st.markdown(f"""
    <style>
    .main {{ direction: {T['dir']}; background-color: #0b120b; color: white; }}
    .stSelectbox label, .stNumberInput label {{ color: #006233 !important; font-weight: bold; }}
    .reportview-container .main .block-container {{ padding-top: 2rem; }}
    .card {{ background: #1a251a; padding: 20px; border-radius: 10px; border-right: 5px solid #d21034; margin-bottom: 20px; }}
    </style>
""", unsafe_allow_html=True)

# --- تحميل ومعالجة البيانات ---
@st.cache_data
def get_data():
    with open('communes_enriched.json', 'r', encoding='utf-8') as f:
        return json.load(f)

data = get_data()

# --- الواجهة الرئيسية ---
st.title(T['title'])

col1, col2 = st.columns([1, 1.5])

with col1:
    st.markdown(f"### الموقع الجغرافي")
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        # اختيار الولاية بالاسم
        wilaya_options = {v: k for k, v in WILAYAS_DZ.items()}
        sel_wilaya_name = st.selectbox(T['wilaya'], list(wilaya_options.keys()))
        sel_wilaya_id = wilaya_options[sel_wilaya_name]
        
        # تصفية البلديات بناءً على رمز الولاية
        relevant_communes = [c for c in data if c['wilaya_id'] == str(int(sel_wilaya_id))]
        commune_names = [c['ar_name'] if st.session_state.lang == 'ar' else c['name'] for c in relevant_communes]
        sel_commune = st.selectbox(T['commune'], commune_names)
        
        # الحصول على إحداثيات البلدية المختارة
        curr_c = next(c for c in relevant_communes if (c['ar_name'] if st.session_state.lang == 'ar' else c['name']) == sel_commune)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"### {T['dims']}")
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        c_h = st.number_input(T['height'], value=3.0)
        c_w = st.number_input(T['width'], value=10.0)
        c_l = st.number_input(T['length'], value=15.0)
        st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown("### الخريطة والموقع")
    # تصحيح الإحداثيات من الملف مباشرة
    lat, lon = float(curr_c['latitude']), float(curr_c['longitude'])
    
    m = folium.Map(location=[lat, lon], zoom_start=12)
    folium.Marker([lat, lon], popup=sel_commune, icon=folium.Icon(color='red')).add_to(m)
    folium_static(m, width=700, height=450)

    if st.button(T['calc']):
        st.success(f"تم تحديد الموقع بنجاح: {sel_commune}، ولاية {sel_wilaya_name}")
