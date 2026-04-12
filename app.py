import streamlit as st
import json
import os

# ==============================
# إعداد الصفحة
# ==============================
st.set_page_config(
    page_title="DTR Thermal Checker",
    layout="wide"
)

# ==============================
# تحميل البيانات
# ==============================
@st.cache_data
def load_data():
    path = "data/data_communes_algeria.json"
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {"wilayas": []}

data = load_data()

# استخراج الولايات
wilayas = [w.get("nom", "غير معروف") for w in data.get("wilayas", [])]

# ==============================
# Sidebar
# ==============================
st.sidebar.title("⚙️ Settings")

lang = st.sidebar.radio("🌐 Language", ["العربية", "Français"])
dark_mode = st.sidebar.toggle("🌙 Dark Mode", True)

# ==============================
# Dark Mode احترافي
# ==============================
if dark_mode:
    st.markdown("""
        <style>
        .stApp {
            background-color: #0e1117;
            color: white;
        }
        .stButton>button {
            background-color: #1f77b4;
            color: white;
            border-radius: 10px;
        }
        .stNumberInput input {
            background-color: #1c1f26;
            color: white;
        }
        </style>
    """, unsafe_allow_html=True)

# ==============================
# Header
# ==============================
st.title("🏗️ DTR Thermal Checker")

if lang == "العربية":
    st.subheader("منصة حساب العزل الحراري حسب DTR")
else:
    st.subheader("Plateforme de calcul thermique selon DTR")

# ==============================
# اختيار الولاية
# ==============================
if len(wilayas) == 0:
    st.warning("⚠️ لم يتم تحميل ملف الولايات")
    wilaya = "غير معروف"
else:
    if lang == "العربية":
        wilaya = st.selectbox("📍 اختر الولاية", wilayas)
    else:
        wilaya = st.selectbox("📍 Choisir la wilaya", wilayas)

# ==============================
# إدخال البيانات
# ==============================
st.markdown("## ⚙️ Paramètres")

col1, col2 = st.columns(2)

with col1:
    if lang == "العربية":
        length = st.number_input("الطول (m)", value=10.0)
        width = st.number_input("العرض (m)", value=8.0)
    else:
        length = st.number_input("Longueur (m)", value=10.0)
        width = st.number_input("Largeur (m)", value=8.0)

with col2:
    if lang == "العربية":
        height = st.number_input("الارتفاع (m)", value=3.0)
    else:
        height = st.number_input("Hauteur (m)", value=3.0)

# ==============================
# تحديد المنطقة المناخية (بسيط)
# ==============================
def get_zone(wilaya):
    for w in data.get("wilayas", []):
        if w.get("nom") == wilaya:
            return w.get("zone", "Inconnue")
    return "Inconnue"

# ==============================
# الحساب
# ==============================
if lang == "العربية":
    button = st.button("🚀 احسب")
else:
    button = st.button("🚀 Calculer")

if button:
    zone = get_zone(wilaya)

    volume = length * width * height
    surface = 2 * (length*width + length*height + width*height)

    # حساب تقريبي (يمكن ربطه لاحقًا بالـ DTR الحقيقي)
    if zone == "A":
        coef = 1.2
    elif zone == "B":
        coef = 1.4
    else:
        coef = 1.6

    Ubat = coef * surface / volume

    st.success("✅ Résultat / النتيجة")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Zone", zone)
    col2.metric("Volume", round(volume, 2))
    col3.metric("Surface", round(surface, 2))
    col4.metric("Ubat", round(Ubat, 3))

# ==============================
# Footer
# ==============================
st.markdown("---")
st.caption("DTR C 3.2/4 - Algeria Thermal Regulation")
