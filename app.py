import streamlit as st
import json

# إعدادات عامة
st.set_page_config(
    page_title="منصة التحقق من العزل الحراري | Plateforme d'isolation thermique",
    layout="centered",
    initial_sidebar_state="expanded"
)

# تحميل بيانات الولايات من ملف JSON (موجود بجانب الكود)
with open("data_communes_algeria.json", "r", encoding="utf-8") as f:
    communes_data = json.load(f)

# اختيار اللغة
lang = st.sidebar.radio("🌐 اختر اللغة | Choisir la langue", ["العربية", "Français"])

# الوضع الليلي
dark_mode = st.sidebar.checkbox("🌙 الوضع الليلي | Mode nuit")

if dark_mode:
    st.markdown(
        """
        <style>
        body { background-color: #1e1e1e; color: #ffffff; }
        </style>
        """,
        unsafe_allow_html=True
    )

# واجهة المستخدم
if lang == "العربية":
    st.title("منصة التحقق من العزل الحراري")
    st.write("أدخل معلومات المبنى للتحقق من مطابقته لمعايير العزل الحراري حسب DTR.")

    wilaya = st.selectbox("اختر الولاية:", list(communes_data.keys()))
    length = st.number_input("أدخل طول المبنى (متر):", min_value=1.0)
    width = st.number_input("أدخل عرض المبنى (متر):", min_value=1.0)
    height = st.number_input("أدخل ارتفاع المبنى (متر):", min_value=1.0)

    if st.button("تحقق"):
        volume = length * width * height
        st.success(f"حجم المبنى: {volume:.2f} متر مكعب")
        st.info("سيتم مقارنة هذا الحجم مع معاملات DTR للتحقق من العزل.")

else:
    st.title("Plateforme de vérification de l'isolation thermique")
    st.write("Entrez les informations du bâtiment pour vérifier sa conformité aux normes d'isolation thermique selon le DTR.")

    wilaya = st.selectbox("Choisissez la wilaya:", list(communes_data.keys()))
    length = st.number_input("Entrez la longueur du bâtiment (m):", min_value=1.0)
    width = st.number_input("Entrez la largeur du bâtiment (m):", min_value=1.0)
    height = st.number_input("Entrez la hauteur du bâtiment (m):", min_value=1.0)

    if st.button("Vérifier"):
        volume = length * width * height
        st.success(f"Volume du bâtiment: {volume:.2f} m³")
        st.info("Ce volume sera comparé aux coefficients DTR pour vérifier l'isolation.")
