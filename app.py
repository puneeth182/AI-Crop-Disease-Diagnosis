"""
Crop Disease Diagnosis Application (Refactored for SOLID Principles)

This Streamlit application provides AI-powered crop disease detection
using a CNN model. It has been completely refactored to strictly follow
all 5 SOLID principles with comprehensive dependency injection.

SOLID Principles Applied Throughout:
- SRP: Each component has a single, well-defined responsibility
  * Presenters handle UI rendering for specific pages
  * Services handle business logic (auth, prediction, upload)
  * Models handle data representation
  
- OCP: System is extensible without modifying existing code
  * New predictors via IPredictor interface
  * New model loaders via IModelLoader interface
  * New pages via new presenters
  
- LSP: All implementations properly substitute their interfaces
  * TorchModelLoader implements IModelLoader
  * DiseasePredictor implements IPredictor
  * All presenters follow consistent patterns
  
- ISP: Focused interfaces - no fat interfaces
  * IPredictor, IModelLoader are minimal
  * Presenters only depend on methods they use
  
- DIP: All dependencies injected via dependency container
  * No direct instantiation of concrete classes
  * All services depend on abstractions
  * Composition root pattern in dependency container

Architecture:
- Dependency Injection Container: Central dependency wiring
- Interfaces: IPredictor, IModelLoader define contracts
- Presenters: UI layer separated from business logic
- Services: Authentication, Prediction, Upload handling
- Database Layer: SQLite with repository pattern
"""

import streamlit as st

# Import from refactored architecture
from src.dependency_container import get_container
from src.errors import log_error


# ---------- Global Setup ----------

# Set page config
st.set_page_config(
    page_title="Crop Disease Diagnosis",
    page_icon="🌾",
    layout="centered",
)

# Initialize dependency container (Composition Root - DIP)
container = get_container()


# Custom CSS for better UI styling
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


# ---------- Main Application ----------

def main():
    """
    Main application entry point.
    
    This function demonstrates SOLID principles:
    - SRP: Only responsible for routing between pages
    - DIP: All dependencies obtained from container
    - OCP: New pages can be added without modifying routing logic
    
    The presenters handle all UI logic, keeping main() focused
    solely on navigation and orchestration.
    """
    
    # Get presenters from dependency container (DIP)
    navigation_presenter = container.get_navigation_presenter()
    
    # Render navigation and get selected page
    page = navigation_presenter.render()
    
    # Route to appropriate presenter based on selection (SRP)
    if page == "Home":
        home_presenter = container.get_home_presenter()
        home_presenter.render()
        
    elif page == "Login":
        login_presenter = container.get_login_presenter()
        login_presenter.render()
        
    elif page == "Register":
        registration_presenter = container.get_registration_presenter()
        registration_presenter.render()
        
    elif page == "Diagnosis":
        # Handle potential model loading errors
        try:
            diagnosis_presenter = container.get_diagnosis_presenter()
            diagnosis_presenter.render()
        except Exception as exc:
            log_error(exc)
            # Show diagnosis page with error state
            diagnosis_presenter = container.get_diagnosis_presenter(
                model_load_error=exc
            )
            diagnosis_presenter.render()


if __name__ == "__main__":
    main()
