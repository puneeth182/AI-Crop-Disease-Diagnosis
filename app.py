"""
Crop Disease Diagnosis Application

This Streamlit application provides AI-powered crop disease detection
using a CNN model. It has been completely refactored to follow all 5
SOLID principles with dependency injection.

SOLID Principles Applied Throughout:
- SRP: Each component has a single, well-defined responsibility
- OCP: System is extensible without modifying existing code
- LSP: All implementations properly substitute their interfaces
- ISP: Focused interfaces - no fat interfaces
- DIP: All dependencies injected via dependency container

Architecture:
- Dependency Injection Container: Central dependency wiring
- Database Layer: SQLite with repository pattern
- Authentication: Password hashing, session management, user repository
- Upload Validation: Composable validator pattern
- Prediction: Model loading and prediction services
"""

import os
import streamlit as st

# Import from new architecture
from src.dependency_container import get_container
from src.errors import (
    map_error_to_user_message,
    log_error,
    UploadError,
    AuthError,
    PredictionError,
)


# ---------- Global Setup ----------

# Set page config
st.set_page_config(
    page_title="Crop Disease Diagnosis",
    page_icon="🌾",
    layout="centered",
)

# Initialize dependency container (Composition Root - DIP)
container = get_container()


# Custom CSS for better icon and emoji display
st.markdown("""
    <style>
    /* Ensure emojis and icons render properly */
    * {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Segoe UI Emoji", 
                     "Segoe UI Symbol", "Apple Color Emoji", "Twemoji", "Noto Color Emoji", 
                     Roboto, "Helvetica Neue", Arial, sans-serif;
    }
    
    /* Style for emoji in headers */
    h1, h2, h3 {
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Segoe UI Emoji", 
                     "Segoe UI Symbol", "Apple Color Emoji", sans-serif;
    }
    
    /* Improve button styling */
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
    }
    
    .stButton>button:hover {
        background-color: #45a049;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        padding-top: 1rem;
    }
    </style>
""", unsafe_allow_html=True)

# Get services from dependency container (DIP - Dependency Inversion Principle)
# All dependencies are injected through the container, not created directly
auth_manager = container.get_auth_manager()
upload_handler = container.get_upload_handler()
predictor = None
model_load_error = None

try:
    predictor = container.get_predictor()
except Exception as exc:  # PredictionError or others
    log_error(exc)
    model_load_error = exc


# ---------- Helper UI Functions ----------

def show_error(exc: Exception):
    err = map_error_to_user_message(exc)
    st.error(f"**{err.title}**\n\n{err.message}")
    if err.suggestion:
        st.info(err.suggestion)


def require_authentication():
    if not auth_manager.is_authenticated():
        st.warning("Please login to continue.")
        st.stop()


# ---------- Pages ----------

def login_page():
    st.title("🌾 Crop Disease Diagnosis")
    st.subheader("Secure Login")

    with st.form("login_form"):
        username = st.text_input("Username", value="", max_chars=50)
        password = st.text_input("Password", type="password", max_chars=50)
        submitted = st.form_submit_button("Login")

        if submitted:
            try:
                auth_manager.authenticate(username, password)
                st.success("Login successful!")
                st.rerun()
            except AuthError as exc:
                show_error(exc)
            except Exception as exc:
                log_error(exc)
                show_error(exc)


def registration_page():
    st.title("🌾 Crop Disease Diagnosis")
    st.subheader("Create New Account")

    with st.form("registration_form"):
        username = st.text_input("Choose Username", value="", max_chars=50, 
                                help="Minimum 3 characters")
        password = st.text_input("Choose Password", type="password", max_chars=50,
                                help="Minimum 6 characters")
        password_confirm = st.text_input("Confirm Password", type="password", max_chars=50)
        submitted = st.form_submit_button("Register")

        if submitted:
            # Validate password match
            if password != password_confirm:
                st.error("Passwords do not match. Please try again.")
            else:
                try:
                    auth_manager.register_user(username, password)
                    st.success(f"Account created successfully for '{username}'! Please login.")
                    st.info("Redirecting to login page...")
                    # Give user time to see the message before rerunning
                    import time
                    time.sleep(1)
                    st.rerun()
                except AuthError as exc:
                    show_error(exc)
                except Exception as exc:
                    log_error(exc)
                    show_error(exc)



def upload_and_predict_page():
    require_authentication()
    
    # Initialize session state for storing analysis history
    if 'analysis_history' not in st.session_state:
        st.session_state.analysis_history = []
    
    st.title("🔬 Disease Prediction for Rice and Pulse Crops")
    
    # Compact header
    st.markdown("""
        <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 12px 15px; border-radius: 8px; margin-bottom: 15px;'>
            <p style='color: white; margin: 0; font-size: 14px; text-align: center;'>
                Upload images to analyze <b>Rice and Pulse</b>, or <b>Crop Leaf</b> disease
            </p>
        </div>
    """, unsafe_allow_html=True)

    if model_load_error:
        st.error("🚫 Model could not be loaded. Please contact the developer.")
        return

    # Compact file uploader section
    st.markdown("""
        <div style='background-color: #f7f8fa; padding: 15px; border-radius: 8px; 
                    border: 1px solid #667eea; margin-bottom: 15px;'>
            <p style='color: #667eea; margin: 0; font-size: 13px; text-align: center;'>
                📤 <b>Upload Crop Leaf Image</b> (JPEG, JPG, PNG • Max 5 MB)
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose an image file", 
        type=["jpg", "jpeg", "png"],
        label_visibility="collapsed",
        key=f"uploader_{len(st.session_state.analysis_history)}"
    )

    if uploaded_file is not None:
        try:
            # Use upload handler from dependency container (DIP)
            uploaded_image = upload_handler.handle_upload(uploaded_file, uploaded_file.name)
            
            # Auto-analyze on upload
            with st.spinner("🔬 Analyzing image..."):
                try:
                    result = predictor.predict(uploaded_image.pil_image)
                    confidence_pct = result.confidence * 100.0
                    
                    # Add to history
                    st.session_state.analysis_history.append({
                        'image': uploaded_image.pil_image,
                        'filename': uploaded_image.filename,
                        'disease': result.disease_name,
                        'confidence': confidence_pct
                    })
                    
                    st.success(f"✅ Analyzed {uploaded_image.filename} successfully!")
                    st.rerun()
                    
                except (PredictionError, Exception) as exc:
                    log_error(exc)
                    show_error(exc)

        except UploadError as exc:
            show_error(exc)
        except Exception as exc:
            log_error(exc)
            show_error(exc)
    
    # Display all analysis results in sequential order
    if st.session_state.analysis_history:
        st.markdown("---")
        st.markdown("### 📊 Analysis Results")
        
        # Clear history button
        col_a, col_b = st.columns([3, 1])
        with col_b:
            if st.button("🗑️ Clear All", use_container_width=True):
                st.session_state.analysis_history = []
                st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Display each result in a compact card format
        for idx, item in enumerate(reversed(st.session_state.analysis_history)):
            # Create container for each result
            st.markdown(f"""
                <div style='background: #f8f9fa; padding: 15px; border-radius: 10px; 
                            margin-bottom: 15px; border-left: 4px solid #667eea;'>
                    <p style='margin: 0; color: #666; font-size: 12px;'>
                        Analysis #{len(st.session_state.analysis_history) - idx}
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns([1, 1.2], gap="medium")
            
            with col1:
                # Display image smaller
                st.image(
                    item['image'],
                    caption=item['filename'],
                    width=280
                )
            
            with col2:
                # Display results compactly
                st.markdown(f"""
                    <div style='background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); 
                                padding: 15px; border-radius: 8px;'>
                        <h4 style='margin: 0 0 10px 0; color: #2e7d32;'>🌿 Diagnosis</h4>
                        <p style='margin: 5px 0; font-size: 14px;'><b>Disease:</b> <code>{item['disease']}</code></p>
                        <p style='margin: 5px 0; font-size: 14px;'><b>Confidence:</b> {item['confidence']:.2f}%</p>
                    </div>
                """, unsafe_allow_html=True)
                
                # Progress bar
                st.progress(item['confidence'] / 100.0)
                
                # Confidence warning/success
                if item['confidence'] < 60.0:
                    st.warning("⚠️ Low confidence - consider re-uploading", icon="⚠️")
                else:
                    st.success("✅ High confidence prediction", icon="✅")
            
            st.markdown("<br>", unsafe_allow_html=True)
    
    else:
        st.info("📂 No images analyzed yet. Upload an image above to begin!")


# ---------- Sidebar Navigation & Routing ----------

def home_page():
    st.title("🌾 AI-Powered Crop Disease Diagnosis")
    st.write(
        """
This platform leverages **deep learning** to analyze images of rice and pulse leaves
and predict the type of disease affecting the crop.

**Key Features:**
- Secure login for users
- Simple and intuitive Streamlit interface
- Image upload and validation
- Real-time disease prediction using a trained CNN model
- Confidence score and low-confidence warnings

Use the sidebar to navigate between **Login** and **Diagnosis** pages.
"""
    )


def main():
    st.sidebar.title("Navigation")

    session = auth_manager.get_current_session()
    if session and session.is_authenticated:
        st.sidebar.success(f"Logged in as: {session.username}")
        page = st.sidebar.radio(
            "Go to",
            options=["Home", "Diagnosis"],
            index=1,
        )
        if st.sidebar.button("Logout"):
            auth_manager.logout()
            st.rerun()
    else:
        page = st.sidebar.radio(
            "Go to",
            options=["Home", "Login", "Register"],
            index=1,
        )

    if page == "Home":
        home_page()
    elif page == "Login":
        login_page()
    elif page == "Register":
        registration_page()
    elif page == "Diagnosis":
        upload_and_predict_page()


if __name__ == "__main__":
    main()
