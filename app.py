import streamlit as st
import json
import os
import folium
from streamlit_folium import folium_static

# ==============================
# إعداد الصفحة
# ==============================
st.set_page_config(
    page_title="DTR Thermal Pro",
    page_icon="🇩🇿",
    layout="wide"
)

# ==============================
# تحميل البيانات
# ==============================
BASE_PATH = "data"

def load_data(filename):
    path = os.path.join(BASE_PATH, filename)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None

# ==============================
# دمج المناطق الحرارية
# ==============================
def get_wilayas():
    base = load_data("data_communes_algeria.json")
    if not base:
        return []

    wilayas = base.get("wilayas", [])
    zone_map = {}

    files = [
        ("communes_zone_A.json", "A"),
        ("communes_zone_A1.json", "A1"),
        ("communes_zone_B.json", "B"),
        ("communes_zone_C.json", "C"),
    ]

    for file, zone in files:
        data = load_data(file)
        if data:
            for item in data:
                if "id" in item:
                    zone_map[item["id"]] = zone

    for w in wilayas:
        w["thermal_zone_winter"] = zone_map.get(
            w["id"], w.get("thermal_zone_winter", "A")
        )

    return wilayas


wilayas_list = get_wilayas()
materials_data = load_data("dtr_materiaux.json")
verification_data = load_data("dtr_verification.json")

# ==============================
# اللغات
# ==============================
if "lang" not in st.session_state:
    st.session_state.lang = "ar"

lang = st.sidebar.selectbox(
    "🌐 Language / اللغة",
    ["ar", "fr", "en"]
)

# ==============================
# الوضع الليلي
# ==============================
dark_mode = st.sidebar.checkbox("🌙 Dark Mode")

# ==============================
# تصميم CSS احترافي
# ==============================
if dark_mode:
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #0f3d2e, #ffffff);
        color: #111;
    }

    .header-box {
        background: #0f3d2e;
        color: white;
        padding: 25px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 20px;
    }

    .card {
        background: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0px 4px 15px rgba(0,0,0,0.2);
    }

    .map-box {
        border: 4px solid #0f3d2e;
        border-radius: 15px;
        padding: 10px;
        background: white;
    }
    </style>
    """, unsafe_allow_html=True)

# ==============================
# النصوص
# ==============================
texts = {
    "ar": {
        "title": "المحلل الحراري للمباني",
        "location": "اختر الولاية",
        "material": "المادة",
        "thickness": "السمك (cm)",
        "calc": "احسب",
        "zone": "المنطقة الحرارية",
        "result": "النتيجة",
        "ok": "مطابق",
        "bad": "غير مطابق"
    },
    "fr": {
        "title": "Analyseur thermique",
        "location": "Choisir la wilaya",
        "material": "Matériau",
        "thickness": "Épaisseur (cm)",
        "calc": "Calculer",
        "zone": "Zone thermique",
        "result": "Résultat",
        "ok": "Conforme",
        "bad": "Non conforme"
    },
    "en": {
        "title": "Thermal Building Analyzer",
        "location": "Select Wilaya",
        "material": "Material",
        "thickness": "Thickness (cm)",
        "calc": "Calculate",
        "zone": "Thermal Zone",
        "result": "Result",
        "ok": "Compliant",
        "bad": "Not Compliant"
    }
}

L = texts[lang]

# ==============================
# الهيدر
# ==============================
st.markdown(f"""
<div class="header-box">
<h1>{L['title']}</h1>
</div>
""", unsafe_allow_html=True)

# ==============================
# layout
# ==============================
col1, col2 = st.columns([1, 1])

# ==============================
# الإدخال
# ==============================
with col1:
    st.markdown('<div class="card">', unsafe_allow_html=True)

    if wilayas_list:
        names = [
            f"{w['id']} - {w.get('name_ar', w.get('name',''))}"
            for w in wilayas_list
        ]

        selected = st.selectbox(L["location"], names)

        current = next(w for w in wilayas_list if str(w["id"]) in selected)

        zone = current.get("thermal_zone_winter", "A")
        lat = current.get("latitude", 36.7)
        lon = current.get("longitude", 3.0)

        st.info(f"{L['zone']}: {zone}")

    if materials_data:
        mat_names = [m["nom"] for m in materials_data["materiaux_homogenes"]]
        selected_mat = st.selectbox(L["material"], mat_names)

        mat = next(
            m for m in materials_data["materiaux_homogenes"]
            if m["nom"] == selected_mat
        )

        thickness = st.number_input(L["thickness"], 1.0, 100.0, 20.0)

    if st.button(L["calc"], use_container_width=True):
        try:
            conductivity = mat["conductivite_thermique_W_mC"]
            U = 1 / ((thickness/100)/conductivity + 0.17)

            c = 1.2
            if verification_data:
                ref = verification_data.get("c_parois_verticales", {})
                logement = ref.get("logement_individuel", {})
                c = logement.get(zone, 1.2)

            st.metric("U", round(U, 3))
            st.metric("C", c)

            if U <= c:
                st.success(L["ok"])
            else:
                st.error(L["bad"])

        except Exception as e:
            st.error(e)

    st.markdown('</div>', unsafe_allow_html=True)

# ==============================
# الخريطة
# ==============================
with col2:
    st.markdown('<div class="map-box">', unsafe_allow_html=True)

    if wilayas_list:
        m = folium.Map(location=[lat, lon], zoom_start=8)

        folium.Marker(
            [lat, lon],
            tooltip=f"Zone {zone}"
        ).add_to(m)

        folium_static(m, width=700, height=500)

    st.markdown('</div>', unsafe_allow_html=True)
