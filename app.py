import streamlit as st
from PIL import Image
import numpy as np

st.set_page_config(
    page_title="AI Skin Care Assistant",
    page_icon="🧴",
    layout="centered"
)

st.title("🧴 AI Skin Care Assistant")
st.write("Upload a clear skin photo for a basic skin analysis.")

uploaded_file = st.file_uploader(
    "📷 Upload your skin photo",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:

    image = Image.open(uploaded_file).convert("RGB")

    st.image(
        image,
        caption="Uploaded Skin Photo",
        use_container_width=True
    )

    if st.button("🔍 Analyze Skin"):

        with st.spinner("Analyzing image..."):

            # Convert image to numpy array
            img_array = np.array(image)

            # Basic image statistics
            brightness = img_array.mean()
            red = img_array[:, :, 0].mean()
            green = img_array[:, :, 1].mean()
            blue = img_array[:, :, 2].mean()

            st.subheader("📋 Basic Skin Analysis")

            # Basic brightness observation
            if brightness < 80:
                st.write("🌑 Image appears dark. Please upload a photo in better lighting.")
            elif brightness > 220:
                st.write("☀️ Image appears very bright. Try avoiding strong direct light.")
            else:
                st.write("💡 Lighting appears reasonably suitable for analysis.")

            # Basic color observation
            if red > green * 1.15:
                st.write("🔴 The image contains relatively higher red tones.")
                st.write(
                    "This can be caused by lighting, camera settings, "
                    "or visible redness. It is not a medical diagnosis."
                )
            else:
                st.write("✅ No strong red-tone variation detected from this basic check.")

            st.subheader("💧 General Skin Care Tips")

            st.write("• Keep your skin clean and moisturized.")
            st.write("• Use sunscreen during daytime.")
            st.write("• Avoid harsh scrubs and excessive exfoliation.")
            st.write("• Drink enough water and maintain a balanced diet.")
            st.write("• Do a patch test before using a new skincare product.")

            st.subheader("⚠️ Important")

            st.info(
                "This application provides basic image-based observations only. "
                "It cannot diagnose acne, eczema, pigmentation, infection, "
                "or any other medical skin condition. "
                "For persistent or severe skin problems, consult a dermatologist."
            )

else:
    st.info("👆 Please upload a JPG, JPEG, or PNG image.")