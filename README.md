# 🌾 Crop Disease Diagnosis System

An AI-powered platform for identifying diseases in rice and pulse crops through deep learning image analysis. Built with PyTorch and Streamlit, following industry-standard SOLID principles for maintainable, scalable code.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-red.svg)](https://pytorch.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B.svg)](https://streamlit.io/)
[![Code style: SOLID](https://img.shields.io/badge/code%20style-SOLID-brightgreen.svg)](https://en.wikipedia.org/wiki/SOLID)

---

## 📑 Table of Contents

- [Features](#-features)
- [Software Architecture (SOLID Principles)](#-software-architecture-solid-principles)
- [Project Structure](#-project-structure)
- [Key Components](#-key-components)
- [Installation](#-installation)
- [Usage](#-usage)
- [Testing](#-testing)
- [Configuration](#-configuration)
- [Technologies](#-technologies)
- [Contributing](#-contributing)

---

## ✨ Features

- 🔐 **Secure Authentication** - User registration and login with bcrypt password hashing
- 🖼️ **Image Upload & Validation** - Support for JPEG, JPG, PNG with size and integrity checks
- 🤖 **AI-Powered Diagnosis** - CNN-based disease detection with confidence scores
- 📊 **Analysis History** - Track multiple predictions with visual results
- 🎨 **Modern UI** - Clean, responsive Streamlit interface
- 🧪 **Comprehensive Testing** - Full test coverage for critical components
- 🏗️ **SOLID Architecture** - Maintainable, extensible, testable codebase

---

## 🏛️ Software Architecture (SOLID Principles)

This project has been **completely refactored** to strictly adhere to SOLID principles, ensuring a scalable, maintainable, and robust codebase.

### 1. Single Responsibility Principle (SRP)

Each module has a **distinct, focused responsibility**, preventing tightly coupled code:

- **`src/prediction_interfaces.py`** - Defines abstract interfaces for prediction services
- **`src/prediction.py`** - Contains two classes with separate responsibilities:
  - `TorchModelLoader` - **Only** handles PyTorch model loading
  - `DiseasePredictor` - **Only** handles disease prediction inference
- **`src/ui_presenters.py`** - Each presenter handles **one page**:
  - `LoginPresenter` - Login page rendering
  - `RegistrationPresenter` - Registration page rendering
  - `DiagnosisPresenter` - Diagnosis page rendering
  - `HomePresenter` - Home page rendering
  - `NavigationPresenter` - Sidebar navigation
- **`src/auth/authentication_manager.py`** - **Only** coordinates authentication operations
- **`src/auth/password_hasher.py`** - **Only** handles password hashing
- **`src/database/user_repository.py`** - **Only** manages user data persistence
- **`src/upload/upload_handler.py`** - **Only** processes file uploads
- **`app.py`** - **Only** handles application routing (reduced from 360 to 154 lines!)

**Before vs After:**
```python
# ❌ BEFORE: Mixed responsibilities
class DiseasePredictor:
    def __init__(self, model_path):
        self.model = self._load_model()  # Loading + Prediction mixed
        
# ✅ AFTER: Separated responsibilities
class TorchModelLoader:  # Only loads models
    def load_model(self) -> nn.Module: ...
    
class DiseasePredictor:  # Only predicts
    def __init__(self, model_loader: IModelLoader):
        self.model = model_loader.load_model()
```

### 2. Open/Closed Principle (OCP)

The system is **open for extension** but **closed for modification**:

- **New Predictors:** Add new prediction strategies (e.g., ensemble, cloud-based) by implementing `IPredictor` interface without changing existing code
- **New Model Loaders:** Add new loading strategies (e.g., from S3, lazy loading) by implementing `IModelLoader` interface
- **New Validators:** Add upload validators via `IFileValidator` interface without modifying `UploadHandler`
- **New Pages:** Add new UI pages by creating new presenter classes without touching routing logic
- **New Hashers:** Add different password hashing algorithms by implementing `IPasswordHasher` interface

**Example Extension:**
```python
# ✅ Add new predictor without modifying existing code
class EnsemblePredictor(IPredictor):
    """Combines predictions from multiple models"""
    def predict(self, image: Image) -> DiagnosisResult:
        # New functionality, zero changes to existing code
        
class CloudModelLoader(IModelLoader):
    """Load models from S3/GCS"""
    def load_model(self) -> nn.Module:
        # New functionality, zero changes to existing code
```

### 3. Liskov Substitution Principle (LSP)

All implementations can be **substituted for their interfaces** without breaking the application:

- Any class implementing `IPredictor` (like `DiseasePredictor`) can be swapped without breaking the UI
- Any class implementing `IModelLoader` (like `TorchModelLoader`) can be swapped in `DiseasePredictor`
- Any class implementing `IPasswordHasher` (like `BcryptPasswordHasher`) works in `AuthenticationManager`
- All presenters follow consistent rendering patterns and can be swapped

**Testing Example:**
```python
# ✅ Easy to mock for testing - LSP in action
class MockPredictor(IPredictor):
    def predict(self, image):
        return DiagnosisResult("Test Disease", 0.95)
        
# Substitute real predictor with mock - no code changes needed
presenter = DiagnosisPresenter(
    predictor=MockPredictor()  # Seamless substitution
)
```

### 4. Interface Segregation Principle (ISP)

Focused, **minimal interfaces** - clients depend only on methods they use:

- **`IPredictor`** - Just 2 methods: `predict()`, `get_class_mapping()`
- **`IModelLoader`** - Just 2 methods: `load_model()`, `get_model_info()`
- **`IPasswordHasher`** - Just 2 methods: `hash_password()`, `verify_password()`
- **`IFileValidator`** - Just 1 method: `validate()`
- **`IDatabaseConnection`** - Only essential database operations
- **`IUserRepository`** - Only user-specific CRUD operations

**No Fat Interfaces:**
```python
# ✅ Focused interfaces
class IPredictor(ABC):
    @abstractmethod
    def predict(self, image: Image) -> DiagnosisResult: pass
    
    @abstractmethod
    def get_class_mapping(self) -> Dict[int, str]: pass
    # That's it! No unnecessary methods.
```

### 5. Dependency Inversion Principle (DIP)

High-level modules **depend on abstractions**, not concrete implementations:

- **`DiseasePredictor`** depends on `IModelLoader`, not `TorchModelLoader`
- **`AuthenticationManager`** depends on `IUserRepository` and `IPasswordHasher`, not concrete classes
- **`UploadHandler`** depends on `IFileValidator`, not specific validators
- **All presenters** receive dependencies via constructor injection
- **`app.py`** gets all services from dependency container, never creates them

**Dependency Injection in Action:**
```python
# ✅ Dependencies injected, not created
class DiseasePredictor:
    def __init__(self, model_loader: IModelLoader, ...):  # Abstraction
        self.model = model_loader.load_model()  # Not: torch.load(...)
        
class DiagnosisPresenter:
    def __init__(self, predictor: IPredictor, ...):  # Abstraction
        self.predictor = predictor  # Not: DiseasePredictor(...)
```

**Composition Root (Dependency Container):**
```python
# ✅ ALL concrete types created in ONE place
class DependencyContainer:
    def get_predictor(self) -> IPredictor:  # Returns interface
        loader = TorchModelLoader(...)  # Concrete type here only
        return DiseasePredictor(loader, ...)  # Wired here only
```

---

## 📁 Project Structure

```
puneeth-cnn/
│
├── app.py                          # Streamlit application entry point (routing only)
│
├── src/                            # Source code modules
│   ├── __init__.py
│   │
│   ├── prediction_interfaces.py   # Abstract interfaces (IPredictor, IModelLoader)
│   ├── prediction.py               # TorchModelLoader + DiseasePredictor
│   ├── model.py                    # CNN model architecture definition
│   ├── transforms.py               # Image preprocessing pipelines
│   ├── ui_presenters.py            # UI presenter classes (SRP)
│   ├── dependency_container.py     # Dependency injection container (DIP)
│   ├── errors.py                   # Custom exceptions and error handling
│   │
│   ├── auth/                       # Authentication module
│   │   ├── __init__.py
│   │   ├── authentication_manager.py   # Coordinates auth operations
│   │   ├── password_hasher.py          # Password hashing (bcrypt)
│   │   └── session_manager.py          # Session management
│   │
│   ├── database/                   # Database layer
│   │   ├── __init__.py
│   │   ├── database_interface.py       # Abstract DB interfaces
│   │   ├── sqlite_database.py          # SQLite implementation
│   │   └── user_repository.py          # User data repository
│   │
│   └── upload/                     # File upload handling
│       ├── __init__.py
│       ├── upload_handler.py           # Upload coordination
│       └── validators.py               # Composable validators
│
├── tests/                          # Test suite
│   ├── __init__.py
│   ├── test_auth.py
│   ├── test_database.py
│   ├── test_upload.py
│   └── test_transforms.py
│
├── config/                         # Configuration files
│   ├── model_config.json           # Model hyperparameters
│   └── class_names.json            # Disease class labels
│
├── data/                           # Data directory
│   ├── users.db                    # User database (SQLite)
│   ├── best_model.pth              # Trained model weights
│   └── [disease_folders]/          # Training/test datasets
│
├── models/                         # Model artifacts
│   ├── best_model.pth              # Production model
│   └── training_history.json       # Training metrics
│
├── scripts/                        # Utility scripts
│   ├── train_model.py              # Model training script
│   ├── predict_test_images.py      # Batch prediction
│   └── verify_setup.py             # Environment verification
│
├── test_images/                    # Sample images for testing
│
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

---

## 🚀 Key Components

### 1. Prediction System

**Files:**
- `src/prediction_interfaces.py` - Abstract interfaces
- `src/prediction.py` - Implementation

**Components:**
- **`IPredictor`** - Abstract interface defining prediction contract
- **`IModelLoader`** - Abstract interface for model loading strategies
- **`TorchModelLoader`** - Loads PyTorch models from disk (implements `IModelLoader`)
- **`DiseasePredictor`** - Performs disease prediction (implements `IPredictor`)

**Features:**
- Separated model loading from prediction (SRP)
- Easy to mock for testing
- Extensible via interfaces (OCP)

---

### 2. Authentication System

**Files:**
- `src/auth/authentication_manager.py`
- `src/auth/password_hasher.py`
- `src/auth/session_manager.py`

**Components:**
- **`AuthenticationManager`** - Coordinates login/registration
- **`BcryptPasswordHasher`** - Secure password hashing (implements `IPasswordHasher`)
- **`SessionManager`** - Manages user sessions with Streamlit

**Features:**
- Bcrypt password hashing (12 rounds)
- Session-based authentication
- Input validation
- Default admin user creation

---

### 3. Database Layer

**Files:**
- `src/database/database_interface.py`
- `src/database/sqlite_database.py`
- `src/database/user_repository.py`

**Components:**
- **`IDatabaseConnection`** - Abstract database interface
- **`SQLiteDatabase`** - SQLite implementation
- **`UserRepository`** - User CRUD operations (implements `IUserRepository`)

**Features:**
- Repository pattern
- Automatic schema initialization
- JSON to SQLite migration
- Transaction support

---

### 4. Upload Validation System

**Files:**
- `src/upload/upload_handler.py`
- `src/upload/validators.py`

**Components:**
- **`UploadHandler`** - Coordinates upload processing
- **`IFileValidator`** - Abstract validator interface
- **`FileFormatValidator`** - Checks file extensions
- **`FileSizeValidator`** - Enforces size limits
- **`ImageIntegrityValidator`** - Validates image can be opened
- **`CompositeValidator`** - Combines multiple validators

**Features:**
- Composable validator pattern
- Format validation (JPEG, JPG, PNG)
- Size limit (5 MB)
- Image integrity checking

---

### 5. UI Presenter Layer

**File:** `src/ui_presenters.py`

**Components:**
- **`LoginPresenter`** - Login page
- **`RegistrationPresenter`** - Registration page
- **`DiagnosisPresenter`** - Disease prediction page
- **`HomePresenter`** - Landing page
- **`NavigationPresenter`** - Sidebar navigation

**Features:**
- Separation of UI and business logic
- Each presenter handles one page (SRP)
- Easy to test independently
- Dependency injection for services

---

### 6. Dependency Injection Container

**File:** `src/dependency_container.py`

**Purpose:**
- Central location for wiring all dependencies (Composition Root)
- Implements singleton pattern for services
- Ensures proper dependency injection throughout app

**Key Methods:**
- `get_predictor()` - Returns `IPredictor` instance
- `get_auth_manager()` - Returns authentication service
- `get_upload_handler()` - Returns upload handler
- `get_login_presenter()` - Returns login presenter
- `get_diagnosis_presenter()` - Returns diagnosis presenter

---

## 🔧 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Virtual environment (recommended)

### Setup Steps

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd puneeth-cnn
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **macOS/Linux:**
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Verify installation:**
   ```bash
   python scripts/verify_setup.py
   ```

---

## 🚀 Usage

### Running the Application

1. **Start the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

2. **Access the application:**
   - Open browser to `http://localhost:8501`

3. **Default credentials:**
   - Username: `admin`
   - Password: `admin123`

### Using the Application

1. **Register a new account** or login with default credentials
2. **Navigate to Diagnosis page**
3. **Upload a crop leaf image** (JPEG, JPG, PNG, max 5MB)
4. **View prediction results** with disease name and confidence score
5. **Analyze multiple images** - history is maintained during session
6. **Clear history** using the "Clear All" button

---

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run with Coverage

```bash
pytest tests/ --cov=src --cov-report=term-missing
```

### Run Specific Test Modules

```bash
# Test authentication
pytest tests/test_auth.py -v

# Test database operations
pytest tests/test_database.py -v

# Test upload validation
pytest tests/test_upload.py -v

# Test image transforms
pytest tests/test_transforms.py -v
```

### Test Coverage

Current test coverage includes:
- ✅ Authentication (login, registration, password hashing)
- ✅ Database operations (user CRUD, migrations)
- ✅ Upload validation (format, size, integrity)
- ✅ Image preprocessing transforms
- ✅ Error handling

---

## ⚙️ Configuration

### Model Configuration

**File:** `config/model_config.json`

```json
{
  "model": {
    "architecture": "CropDiseaseClassifier",
    "input_size": 224,
    "num_classes": 3
  },
  "preprocessing": {
    "resize": [224, 224],
    "normalize": {
      "mean": [0.485, 0.456, 0.406],
      "std": [0.229, 0.224, 0.225]
    }
  }
}
```

### Class Names

**File:** `config/class_names.json`

```json
{
  "classes": [
    "Bacterial leaf blight",
    "Brown spot",
    "Leaf smut"
  ]
}
```

### Environment Variables

You can customize paths via environment variables:
- `DB_PATH` - Database file path (default: `data/users.db`)
- `MODEL_PATH` - Model weights path (default: `data/best_model.pth`)

---

## 🛠️ Technologies

### Core Technologies

- **Python 3.8+** - Programming language
- **PyTorch 2.0+** - Deep learning framework
- **Streamlit 1.28+** - Web application framework
- **SQLite** - Database

### Key Libraries

- **torchvision** - Image transformations and models
- **Pillow (PIL)** - Image processing
- **bcrypt** - Password hashing
- **pytest** - Testing framework
- **pytest-cov** - Test coverage

### Architecture Patterns

- **Dependency Injection** - via Container pattern
- **Repository Pattern** - for data access
- **Composite Pattern** - for validators
- **Presenter Pattern** - for UI logic
- **Factory Pattern** - for object creation

---

## 📊 Performance

- **Model Inference:** ~50-100ms per image (CPU)
- **Image Upload:** Max 5MB, validated in <100ms
- **Authentication:** bcrypt hashing ~200ms
- **Database Queries:** <10ms (SQLite)

---

## 🤝 Contributing

### Development Setup

1. Install development dependencies:
   ```bash
   pip install -r requirements.txt
   pip install pytest pytest-cov black flake8
   ```

2. Run code formatting:
   ```bash
   black src/ tests/
   ```

3. Run linting:
   ```bash
   flake8 src/ tests/
   ```

4. Run tests before committing:
   ```bash
   pytest tests/ --cov=src
   ```

### Code Style

This project follows:
- **SOLID Principles** - strictly enforced
- **PEP 8** - Python style guide
- **Type Hints** - for better code clarity
- **Docstrings** - comprehensive documentation

---

## 📝 License

This project is part of an internship program at Infosys Springboard.

---

## 👥 Authors

- **Puneeth** - AI & Data Science Intern

---

## 🙏 Acknowledgments

- Infosys Springboard Internship Program
- PyTorch and Streamlit communities
- SOLID principles advocates

---

## 📮 Support

For issues or questions:
1. Check existing documentation
2. Review test cases for examples
3. Contact the development team

---

**Built with ❤️ following SOLID principles for clean, maintainable code**