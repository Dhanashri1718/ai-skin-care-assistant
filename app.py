import base64
import streamlit as st
from openai import OpenAI

# -------------------------------------------------
# PAGE CONFIG
# -------------------------------------------------
st.set_page_config(
    page_title="AI Skin Care Assistant",
    page_icon="🧴",
    layout="centered"
)

# -------------------------------------------------
# CUSTOM UI
# -------------------------------------------------
st.markdown("""
<style>

.main {
    background-color: #f8fbfc;
}

.block-container {
    max-width: 850px;
    padding-top: 2rem;
}

.hero {
    text-align: center;
    padding: 25px 15px 20px 15px;
}

.hero-icon {
    font-size: 55px;
}

.hero-title {
    font-size: 38px;
    font-weight: 700;
    margin-bottom: 5px;
}

.hero-subtitle {
    font-size: 17px;
    opacity: 0.75;
}

.section-card {
    padding: 22px;
    border-radius: 18px;
    border: 1px solid #e5e7eb;
    margin-top: 18px;
    margin-bottom: 18px;
}

.result-card {
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #dbeafe;
    margin-top: 20px;
}

.disclaimer {
    padding: 15px;
    border-radius: 14px;
    margin-top: 20px;
    font-size: 14px;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------------------------
# HEADER
# -------------------------------------------------
st.markdown("""
<div class="hero">
    <div class="hero-icon">🧴</div>
    <div class="hero-title">AI Skin Care Assistant</div>
    <div class="hero-subtitle">
        Smart skin & beauty guidance using AI-powered image analysis
    </div>
</div>
""", unsafe_allow_html=True)

st.divider()

# -------------------------------------------------
# HUGGING FACE
# -------------------------------------------------
HF_TOKEN = st.secrets.get("HF_TOKEN")

if not HF_TOKEN:
    st.error("HF_TOKEN is missing from Streamlit Secrets.")
    st.stop()

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN
)

# KEEP YOUR WORKING MODEL
MODEL = "google/gemma-4-31B-it:cerebras"

# -------------------------------------------------
# PHOTO SECTION
# -------------------------------------------------
st.markdown("### 📷 Upload Your Skin Photo")

st.caption(
    "For better results, upload a clear and well-lit photo."
)

uploaded_file = st.file_uploader(
    "Choose a JPG, JPEG or PNG image",
    type=["jpg", "jpeg", "png"],
    label_visibility="collapsed"
)

image_data = None

if uploaded_file is not None:

    image_bytes = uploaded_file.getvalue()

    st.image(
        image_bytes,
        caption="Your Uploaded Skin Photo",
        use_container_width=True
    )

    image_data = base64.b64encode(image_bytes).decode("utf-8")

    st.success("✅ Photo uploaded successfully")

# -------------------------------------------------
# QUESTION SECTION
# -------------------------------------------------
st.markdown("### 💬 Ask Your Question")

st.caption(
    "Ask anything about skincare, skin appearance or beauty."
)

question = st.text_area(
    "Your question",
    placeholder=(
        "Example:\n"
        "• What skincare routine is suitable for my skin?\n"
        "• Why does my skin look dull?\n"
        "• What can I do about these dark spots?"
    ),
    height=120,
    label_visibility="collapsed"
)

# -------------------------------------------------
# ANALYZE BUTTON
# -------------------------------------------------
st.markdown("")

analyze = st.button(
    "🔍 Analyze & Get AI Advice",
    use_container_width=True
)

# -------------------------------------------------
# AI ANALYSIS
# -------------------------------------------------
if analyze:

    if uploaded_file is None and not question.strip():
        st.warning(
            "📷 Please upload a photo or 💬 enter a question first."
        )
        st.stop()

    with st.spinner("🤖 AI is analyzing your request..."):

        try:

            system_prompt = """
You are an AI Skin Care and Beauty Assistant.

Analyze the uploaded image when available and answer the user's
skincare or beauty question.

Organize the answer into:

1. 🔎 Skin Observations
Mention only visible characteristics that can reasonably be observed:
- acne-like appearance
- redness
- pigmentation or dark spots
- uneven skin tone
- dryness
- oily/shiny appearance
- visible pores
- skin texture
- dull-looking appearance
- under-eye appearance

2. 🧴 Skincare Recommendations
Give simple general skincare suggestions.

3. ✨ Beauty Recommendations
Give general beauty and skincare suggestions.

4. 💬 Answer to Your Question
Directly answer the user's question.

IMPORTANT:
Do not diagnose a disease or medical condition from an image.

Use terms such as "possible concern", "visible observation",
or "may be associated with" rather than confirming a disease.

Do not recommend prescription medicines.

For severe, painful, persistent, spreading, infected, or rapidly
changing skin problems, recommend consultation with a qualified
dermatologist.

Always mention that image-based observations are not a medical diagnosis.

Keep the response clear, practical and easy to understand.
"""

            content = []

            # IMAGE
            if image_data:

                content.append(
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": (
                                f"data:{uploaded_file.type};"
                                f"base64,{image_data}"
                            )
                        }
                    }
                )

            # QUESTION
            if question.strip():

                content.append(
                    {
                        "type": "text",
                        "text": question
                    }
                )

            else:

                content.append(
                    {
                        "type": "text",
                        "text": (
                            "Analyze this skin image and provide "
                            "skin observations, skincare recommendations "
                            "and beauty recommendations."
                        )
                    }
                )

            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": content
                    }
                ],
                max_tokens=800,
                temperature=0.3
            )

            answer = response.choices[0].message.content

            # -------------------------------------------------
            # RESULT
            # -------------------------------------------------
            st.markdown("---")

            st.markdown("### 🤖 AI Skin & Beauty Analysis")

            st.markdown(
                '<div class="result-card">',
                unsafe_allow_html=True
            )

            st.markdown(answer)

            st.markdown("</div>", unsafe_allow_html=True)

            # -------------------------------------------------
            # DISCLAIMER
            # -------------------------------------------------
            st.markdown(
                """
                <div class="disclaimer">
                ⚠️ <b>Medical Disclaimer:</b><br>
                This application provides general AI-based observations
                and skincare information. It cannot confirm or diagnose
                a medical skin condition. For persistent, painful,
                severe, or concerning skin problems, consult a qualified
                dermatologist.
                </div>
                """,
                unsafe_allow_html=True
            )

        except Exception as e:

            st.error("❌ AI request failed.")

            error_text = str(e)

            if "503" in error_text or "capacity" in error_text.lower():

                st.warning(
                    "The AI provider is temporarily busy. "
                    "Please try again later."
                )

            elif "401" in error_text or "403" in error_text:

                st.warning(
                    "There may be an issue with the Hugging Face token "
                    "or its permissions."
                )

            else:

                st.code(error_text)

# -------------------------------------------------
# FOOTER
# -------------------------------------------------
st.divider()

st.caption(
    "🧴 AI Skin Care Assistant • General skincare & beauty guidance"
)