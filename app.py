import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv
import base64

# Load environment variables (for local testing)
load_dotenv()

# --- API Client Configuration ---
# Priority: 1. Streamlit Secrets (for Cloud) | 2. Direct String (Backup)
api_key = st.secrets.get("GEMINI_API_KEY", "AIzaSyBloigcRmCOZnxgAC794HnhWJenI2m0i5E")

client = OpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# --- Helper Functions ---
def encode_image(image_file):
    """Encodes the uploaded image to base64 for the Vision API."""
    try:
        return base64.b64encode(image_file.read()).decode('utf-8')
    except Exception as e:
        st.error(f"Image encoding error: {e}")
        return None

# --- Page Configuration ---
st.set_page_config(page_title="Ustaad AI - Digital Tutor", page_icon="🎓", layout="centered")

# Professional Styling
st.markdown("""
    <style>
    .stApp { background-color: #fcfcfc; }
    .stButton>button { width: 100%; border-radius: 10px; background-color: #1a73e8; color: white; font-weight: bold; }
    .stTextInput>div>div>input { border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)

# --- Sidebar Management ---
with st.sidebar:
    st.title("🎓 Tutor Settings")
    st.info("Set your academic details.")
    
    selected_grade = st.selectbox("Select Grade:", ["9th", "10th", "11th (FSc-I)", "12th (FSc-II)"])
    selected_subject = st.selectbox("Select Subject:", ["Physics", "Chemistry", "Biology", "Mathematics", "Computer Science"])
    
    st.divider()
    
    st.subheader("Learning Progress")
    progress_val = st.slider("Concept Clarity", 0, 100, 75)
    st.progress(progress_val / 100)
    
    if st.button("Reset Chat Session"):
        st.session_state.messages = []
        st.rerun()

# --- Main App Interface ---
st.title("Ustaad AI: Your Personal Tutor")
st.caption(f"Currently helping with {selected_subject} for {selected_grade}")

# File uploader
uploaded_image = st.file_uploader("Upload an image of a problem (Optional)", type=["jpg", "png", "jpeg"])

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Conversation History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --- AI Interaction Logic ---
if user_input := st.chat_input("Type your question here..."):
    # Display User Message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate Response
    with st.chat_message("assistant"):
        try:
            # Prepare multimodal content
            content_list = [{"type": "text", "text": user_input}]
            
            if uploaded_image:
                img_b64 = encode_image(uploaded_image)
                if img_b64:
                    content_list.append({
                        "type": "image_url", 
                        "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}
                    })
            
            # Professional System Instructions
            system_instruction = f"""
            Role: Expert Tutor for {selected_grade} {selected_subject} (Pakistan Curriculum).
            Style: Friendly, supportive, and clear. 
            Language: Respond in Roman Urdu (Hinglish).
            Method: Use local Pakistani analogies. Solve image problems step-by-step.
            Final Task: Always end with a very short practice question (MCQ).
            """

            # Calling the API
            # NOTE: If "models/gemini-1.5-flash" fails, try just "gemini-1.5-flash"
            response = client.chat.completions.create(
                model="models/gemini-1.5-flash", 
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": content_list}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            full_response = response.choices[0].message.content
            st.markdown(full_response)
            
            # Store Response
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            error_msg = str(e)
            if "404" in error_msg:
                st.error("Model Path Error: Trying alternative connection...")
                # Automatic Fallback attempt (without 'models/' prefix)
                try:
                    fallback_res = client.chat.completions.create(
                        model="gemini-1.5-flash",
                        messages=[
                            {"role": "system", "content": system_instruction},
                            {"role": "user", "content": content_list}
                        ]
                    )
                    st.markdown(fallback_res.choices[0].message.content)
                except:
                    st.error("Deployment Error: Model not found. Please verify API settings.")
            else:
                st.error(f"Unexpected Error: {error_msg}")