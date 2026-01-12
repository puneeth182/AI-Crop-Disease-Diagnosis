"""
UI Presenters Module

This module provides presenter classes for Streamlit UI pages, separating
UI rendering logic from business logic coordination.

SOLID Principles Applied:
- SRP: Each presenter handles one page/feature
- DIP: Presenters depend on injected service abstractions
- OCP: New pages can be added without modifying existing presenters
- ISP: Presenters only use methods they need from services
"""

import streamlit as st
import time
from typing import Optional

from .prediction_interfaces import IPredictor
from .auth.authentication_manager import AuthenticationManager
from .upload.upload_handler import UploadHandler
from .chatbot_component import BotpressChat
from .errors import (
    AuthError,
    UploadError,
    PredictionError,
    map_error_to_user_message,
    log_error
)
from .pdf_report_generator import PDFReportGenerator
from .disease_info_provider import DiseaseInfoProvider


class ErrorHandler:
    """
    Utility class for displaying errors in Streamlit UI.
    
    SOLID Principles:
    - SRP: Single responsibility - error display formatting
    - OCP: Can be extended with different error display strategies
    """
    
    @staticmethod
    def show_error(exc: Exception) -> None:
        """
        Display error message in Streamlit UI.
        
        Args:
            exc: Exception to display
        """
        err = map_error_to_user_message(exc)
        st.error(f"**{err.title}**\n\n{err.message}")
        if err.suggestion:
            st.info(err.suggestion)


class LoginPresenter:
    """
    Presenter for login page.
    
    Handles login form rendering and authentication coordination.
    
    SOLID Principles:
    - SRP: Single responsibility - login page presentation
    - DIP: Depends on AuthenticationManager abstraction
    - ISP: Only uses authenticate() method from auth manager
    """
    
    def __init__(self, auth_manager: AuthenticationManager):
        """
        Initialize login presenter.
        
        Args:
            auth_manager: Authentication service (injected dependency)
        """
        self.auth_manager = auth_manager
        self.error_handler = ErrorHandler()
    
    def render(self) -> None:
        """Render login page UI."""
        st.title("🌾 Crop Disease Diagnosis")
        st.subheader("Secure Login")

        with st.form("login_form"):
            username = st.text_input("Username", value="", max_chars=50)
            password = st.text_input("Password", type="password", max_chars=50)
            submitted = st.form_submit_button("Login")

            if submitted:
                try:
                    # Delegate authentication to auth manager (SRP)
                    self.auth_manager.authenticate(username, password)
                    st.success("Login successful!")
                    st.rerun()
                except AuthError as exc:
                    self.error_handler.show_error(exc)
                except Exception as exc:
                    log_error(exc)
                    self.error_handler.show_error(exc)


class RegistrationPresenter:
    """
    Presenter for registration page.
    
    Handles registration form rendering and user creation coordination.
    
    SOLID Principles:
    - SRP: Single responsibility - registration page presentation
    - DIP: Depends on AuthenticationManager abstraction
    - ISP: Only uses register_user() method from auth manager
    """
    
    def __init__(self, auth_manager: AuthenticationManager):
        """
        Initialize registration presenter.
        
        Args:
            auth_manager: Authentication service (injected dependency)
        """
        self.auth_manager = auth_manager
        self.error_handler = ErrorHandler()
    
    def render(self) -> None:
        """Render registration page UI."""
        st.title("🌾 Crop Disease Diagnosis")
        st.subheader("Create New Account")

        with st.form("registration_form"):
            username = st.text_input(
                "Choose Username", 
                value="", 
                max_chars=50,
                help="Minimum 3 characters"
            )
            password = st.text_input(
                "Choose Password",
                type="password",
                max_chars=50,
                help="Minimum 6 characters"
            )
            password_confirm = st.text_input(
                "Confirm Password",
                type="password",
                max_chars=50
            )
            submitted = st.form_submit_button("Register")

            if submitted:
                # Validate password match
                if password != password_confirm:
                    st.error("Passwords do not match. Please try again.")
                else:
                    try:
                        # Delegate user creation to auth manager (SRP)
                        self.auth_manager.register_user(username, password)
                        st.success(f"Account created successfully for '{username}'! Please login.")
                        st.info("Redirecting to login page...")
                        time.sleep(1)
                        st.rerun()
                    except AuthError as exc:
                        self.error_handler.show_error(exc)
                    except Exception as exc:
                        log_error(exc)
                        self.error_handler.show_error(exc)


class DiagnosisPresenter:
    """
    Presenter for diagnosis/prediction page.
    
    Handles image upload, prediction, and results display.
    
    SOLID Principles:
    - SRP: Single responsibility - diagnosis page presentation
    - DIP: Depends on IPredictor and UploadHandler abstractions
    - ISP: Only uses specific methods from injected services
    """
    
    def __init__(
        self,
        auth_manager: AuthenticationManager,
        predictor: Optional[IPredictor],
        upload_handler: UploadHandler,
        disease_info_provider: Optional[DiseaseInfoProvider] = None,
        model_load_error: Optional[Exception] = None
    ):
        """
        Initialize diagnosis presenter.
        
        Args:
            auth_manager: Authentication service
            predictor: Prediction service (None if model failed to load)
            upload_handler: Upload handling service
            disease_info_provider: Disease information lookup service
            model_load_error: Error from model loading (if any)
        """
        self.auth_manager = auth_manager
        self.predictor = predictor
        self.upload_handler = upload_handler
        self.disease_info_provider = disease_info_provider
        self.model_load_error = model_load_error
        self.error_handler = ErrorHandler()
    
    def render(self) -> None:
        """Render diagnosis page UI."""
        # Check authentication
        if not self.auth_manager.is_authenticated():
            st.warning("Please login to continue.")
            st.stop()
        
        # Initialize session state
        if 'analysis_history' not in st.session_state:
            st.session_state.analysis_history = []
        
        st.title("🔬 Disease Prediction for Rice and Pulse Crops")
        
        # Header
        st.markdown("""
            <div style='background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 12px 15px; border-radius: 8px; margin-bottom: 15px;'>
                <p style='color: white; margin: 0; font-size: 14px; text-align: center;'>
                    Upload images to analyze <b>Rice and Pulse</b>, or <b>Crop Leaf</b> disease
                </p>
            </div>
        """, unsafe_allow_html=True)

        # Check model availability
        if self.model_load_error:
            st.error("🚫 Model could not be loaded. Please contact the developer.")
            return

        # File uploader section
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
            self._handle_upload(uploaded_file)
        
        # Display analysis results
        self._display_results()
    
    def _handle_upload(self, uploaded_file) -> None:
        """
        Handle file upload and prediction.
        
        Args:
            uploaded_file: Streamlit uploaded file object
        """
        try:
            # Use upload handler to validate and process (DIP)
            uploaded_image = self.upload_handler.handle_upload(
                uploaded_file,
                uploaded_file.name
            )
            
            # Auto-analyze on upload
            with st.spinner("🔬 Analyzing image..."):
                try:
                    # Use predictor to make prediction (DIP)
                    result = self.predictor.predict(uploaded_image.pil_image)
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
                    self.error_handler.show_error(exc)

        except UploadError as exc:
            self.error_handler.show_error(exc)
        except Exception as exc:
            log_error(exc)
            self.error_handler.show_error(exc)
    
    def _display_results(self) -> None:
        """Display analysis results history."""
        if not st.session_state.analysis_history:
            st.info("📂 No images analyzed yet. Upload an image above to begin!")
            return
        
        st.markdown("---")
        st.markdown("### 📊 Analysis Results")
        
        # Action buttons row: Download Full History + Clear All
        col_a, col_b, col_c = st.columns([2, 1.2, 1])
        
        with col_b:
            # Download Full History PDF button
            if len(st.session_state.analysis_history) >= 1:
                try:
                    pdf_generator = PDFReportGenerator()
                    
                    # Collect disease info for all items in history
                    disease_info_list = []
                    if self.disease_info_provider:
                        for item in st.session_state.analysis_history:
                            disease_info = self.disease_info_provider.get_disease_info(item['disease'])
                            disease_info_list.append(disease_info)
                    
                    pdf_bytes, pdf_filename = pdf_generator.generate_full_history_report(
                        st.session_state.analysis_history,
                        disease_info_list=disease_info_list if disease_info_list else None
                    )
                    st.download_button(
                        label="📥 Full History PDF",
                        data=pdf_bytes,
                        file_name=pdf_filename,
                        mime="application/pdf",
                        key="download_full_history_btn",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"Error preparing full history PDF: {str(e)}")
        
        with col_c:
            if st.button("🗑️ Clear All", use_container_width=True, key="clear_all_btn"):
                st.session_state.analysis_history = []
                st.rerun()
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Display each result
        for idx, item in enumerate(reversed(st.session_state.analysis_history)):
            self._display_result_card(idx, item)
    
    def _display_result_card(self, idx: int, item: dict) -> None:
        """
        Display a single analysis result card.
        
        Args:
            idx: Index of result (reversed)
            item: Result data dictionary
        """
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
            st.image(
                item['image'],
                caption=item['filename'],
                width=280
            )
        
        with col2:
            st.markdown(f"""
                <div style='background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%); 
                            padding: 15px; border-radius: 8px;'>
                    <h4 style='margin: 0 0 10px 0; color: #2e7d32;'>🌿 Diagnosis</h4>
                    <p style='margin: 5px 0; font-size: 14px;'><b>Disease:</b> <code>{item['disease']}</code></p>
                    <p style='margin: 5px 0; font-size: 14px;'><b>Confidence:</b> {item['confidence']:.2f}%</p>
                </div>
            """, unsafe_allow_html=True)
            
            st.progress(item['confidence'] / 100.0)
            
            if item['confidence'] < 60.0:
                st.warning("⚠️ Low confidence - consider re-uploading", icon="⚠️")
            else:
                st.success("✅ High confidence prediction", icon="✅")
            
            # PDF Download Button - Generate and download in one click
            analysis_num = len(st.session_state.analysis_history) - idx
            
            try:
                pdf_generator = PDFReportGenerator()
                
                # Get disease info for this prediction
                disease_info = None
                if self.disease_info_provider:
                    disease_info = self.disease_info_provider.get_disease_info(item['disease'])
                
                pdf_bytes, pdf_filename = pdf_generator.generate_report(
                    filename=item['filename'],
                    disease=item['disease'],
                    confidence=item['confidence'],
                    image=item['image'],
                    disease_info=disease_info
                )
                
                # Single button for download (generates PDF on-the-fly)
                st.download_button(
                    label="📥 Download PDF Report",
                    data=pdf_bytes,
                    file_name=pdf_filename,
                    mime="application/pdf",
                    key=f"download_pdf_btn_{analysis_num}",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Error preparing PDF: {str(e)}")
        
        # Display disease details from Excel
        self._display_disease_details(item['disease'])
        
        st.markdown("<br>", unsafe_allow_html=True)
    
    def _display_disease_details(self, disease_name: str) -> None:
        """
        Display comprehensive disease information from Excel.
        
        Args:
            disease_name: The predicted disease name
        """
        if self.disease_info_provider is None:
            return
        
        disease_info = self.disease_info_provider.get_disease_info(disease_name)
        
        if disease_info is None:
            st.warning(f"ℹ️ Detailed information not available for '{disease_name}'")
            return
        
        # Check if it's a healthy leaf
        if self.disease_info_provider.is_healthy(disease_name):
            st.success("🎉 **Great news!** Your crop appears to be healthy.")
            with st.expander("🌱 Tips for Maintaining Healthy Crops", expanded=False):
                st.markdown(f"""
**Cultural Practices:**
{disease_info.get('management_cultural', 'N/A')}

**Recommended Practices:**
{disease_info.get('management_resistance', 'N/A')}
                """)
            return
        
        st.markdown("---")
        st.markdown("#### 📋 Disease Details")
        
        # Disease Overview Section
        with st.expander("🔬 Disease Overview", expanded=True):
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"**🦠 Causal Organism:**")
                st.info(disease_info.get('causal_organism', 'N/A'))
            with col_b:
                st.markdown(f"**🌡️ Favourable Conditions:**")
                st.info(disease_info.get('favourable_conditions', 'N/A'))
            
            st.markdown(f"**🩺 Symptoms:**")
            st.warning(disease_info.get('symptoms', 'N/A'))
        
        # Occurrence Section
        with st.expander("🌍 Occurrence & Distribution", expanded=False):
            st.markdown(disease_info.get('occurrence', 'N/A'))
        
        # Management Recommendations Section
        with st.expander("🌱 Management Recommendations", expanded=True):
            tabs = st.tabs(["🌾 Cultural", "🛡️ Resistance", "🌿 Biological", "🧪 Chemical"])
            
            with tabs[0]:
                st.markdown("**Cultural Practices:**")
                st.markdown(disease_info.get('management_cultural', 'N/A'))
            
            with tabs[1]:
                st.markdown("**Host Plant Resistance:**")
                st.markdown(disease_info.get('management_resistance', 'N/A'))
            
            with tabs[2]:
                st.markdown("**Biological Control:**")
                st.markdown(disease_info.get('management_biological', 'N/A'))
            
            with tabs[3]:
                st.markdown("**Chemical & Fertilizers:**")
                st.markdown(disease_info.get('management_chemical', 'N/A'))
    
    def _render_chatbot(self) -> None:
        """
        Legacy method for floating chatbot.
        In the current version, the chatbot is rendered in the sidebar navigation.
        """
        pass


class HomePresenter:
    """
    Presenter for home/landing page.
    
    SOLID Principles:
    - SRP: Single responsibility - home page presentation
    - OCP: Can be extended with more content sections
    """
    
    def render(self) -> None:
        """Render home page UI."""
        st.title("🌾 AI-Powered Crop Disease Diagnosis")
        st.write("""
This platform leverages **deep learning** to analyze images of rice and pulse leaves
and predict the type of disease affecting the crop.

**Key Features:**
- Secure login for users
- Simple and intuitive Streamlit interface
- Image upload and validation
- Real-time disease prediction using a trained CNN model
- Confidence score and low-confidence warnings

Use the sidebar to navigate between **Login** and **Diagnosis** pages.
        """)


class NavigationPresenter:
    """
    Presenter for sidebar navigation.
    
    SOLID Principles:
    - SRP: Single responsibility - navigation rendering
    - DIP: Depends on AuthenticationManager for session state
    """
    
    def __init__(self, auth_manager: AuthenticationManager):
        """
        Initialize navigation presenter.
        
        Args:
            auth_manager: Authentication service
        """
        self.auth_manager = auth_manager
    
    def render(self) -> str:
        """
        Render navigation sidebar and return selected page.
        
        Returns:
            str: Selected page name
        """
        st.sidebar.title("Navigation")

        session = self.auth_manager.get_current_session()
        
        if session and session.is_authenticated:
            # Authenticated navigation
            # User info and Logout at top
            col1, col2 = st.sidebar.columns([2, 1])
            with col1:
                st.success(f"👤 {session.username}")
            with col2:
                if st.button("Logout", key="logout_btn", use_container_width=True):
                    self.auth_manager.logout()
                    st.rerun()
            
            st.sidebar.markdown("---")
            
            # Navigation options
            page = st.sidebar.radio(
                "Go to",
                options=["Home", "Diagnosis"],
                index=1,
            )
            
            # Chatbot in sidebar (always visible for authenticated users)
            chatbot = BotpressChat()
            chatbot.render_sidebar()
            
        else:
            # Unauthenticated navigation
            page = st.sidebar.radio(
                "Go to",
                options=["Home", "Login", "Register"],
                index=1,
            )
        
        return page

