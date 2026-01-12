"""
Dependency Injection Container

This module provides a centralized location for creating and wiring
all application dependencies, implementing the Composition Root pattern.

SOLID Principles Applied:
- DIP: All dependencies are created and injected here
- SRP: Single responsibility - dependency construction and wiring
- OCP: New dependencies can be added without modifying existing code
"""

import os
from typing import Optional

from .database.sqlite_database import SQLiteDatabase
from .database.user_repository import UserRepository
from .auth.password_hasher import BcryptPasswordHasher
from .auth.session_manager import SessionManager
from .auth.authentication_manager import AuthenticationManager
from .upload.upload_handler import create_default_upload_handler
from .disease_info_provider import DiseaseInfoProvider


class DependencyContainer:
    """
    Dependency Injection Container (Composition Root).
    
    This class is responsible for creating and wiring all application
    dependencies. It follows the Dependency Inversion Principle by
    ensuring that high-level modules receive their dependencies rather
    than creating them.
    
    This is the ONLY place in the application where concrete implementations
    are instantiated and wired together. All other code depends on abstractions.
    
    SOLID Principles:
    - SRP: Single responsibility - dependency management
    - DIP: Composition root for dependency injection
    - OCP: New dependencies can be added as needed
    """
    
    def __init__(
        self,
        db_path: str = "data/users.db",
        model_path: str = "data/best_model.pth",
        class_config_path: str = "config/class_names.json",
        legacy_users_json: str = "data/users.json"
    ):
        """
        Initialize dependency container with configuration.
        
        Args:
            db_path: Path to SQLite database file
            model_path: Path to trained model file
            class_config_path: Path to class names configuration
            legacy_users_json: Path to legacy JSON user file (for migration)
        """
        self.db_path = db_path
        self.model_path = model_path
        self.class_config_path = class_config_path
        self.legacy_users_json = legacy_users_json
        
        # Cached instances (singleton pattern for services)
        self._database: Optional[SQLiteDatabase] = None
        self._user_repository: Optional[UserRepository] = None
        self._password_hasher: Optional[BcryptPasswordHasher] = None
        self._session_manager: Optional[SessionManager] = None
        self._auth_manager: Optional[AuthenticationManager] = None
        self._predictor = None
        self._upload_handler = None
        self._disease_info_provider: Optional[DiseaseInfoProvider] = None
        
        # Cached UI presenters
        self._login_presenter = None
        self._registration_presenter = None
        self._diagnosis_presenter = None
        self._home_presenter = None
        self._navigation_presenter = None
    
    def get_database(self) -> SQLiteDatabase:
        """
        Get SQLite database instance (singleton).
        
        Returns:
            SQLiteDatabase: Database connection
        """
        if self._database is None:
            self._database = SQLiteDatabase(self.db_path)
            self._database.connect()
            self._database.initialize_schema()
        return self._database
    
    def get_user_repository(self) -> UserRepository:
        """
        Get user repository instance (singleton).
        
        Demonstrates DIP: UserRepository depends on IDatabaseConnection,
        not SQLiteDatabase specifically.
        
        Returns:
            UserRepository: User data repository
        """
        if self._user_repository is None:
            database = self.get_database()
            self._user_repository = UserRepository(database)
            
            # Migrate from legacy JSON if exists
            if os.path.exists(self.legacy_users_json):
                migrated_count = self._user_repository.migrate_from_json(
                    self.legacy_users_json
                )
                if migrated_count > 0:
                    print(f"Migrated {migrated_count} users from JSON to SQLite")
        
        return self._user_repository
    
    def get_password_hasher(self) -> BcryptPasswordHasher:
        """
        Get password hasher instance (singleton).
        
        Returns:
            BcryptPasswordHasher: Password hashing service
        """
        if self._password_hasher is None:
            self._password_hasher = BcryptPasswordHasher(rounds=12)
        return self._password_hasher
    
    def get_session_manager(self) -> SessionManager:
        """
        Get session manager instance (singleton).
        
        Returns:
            SessionManager: Session management service
        """
        if self._session_manager is None:
            self._session_manager = SessionManager()
        return self._session_manager
    
    def get_auth_manager(self) -> AuthenticationManager:
        """
        Get authentication manager instance (singleton).
        
        Demonstrates DIP: AuthenticationManager receives its dependencies
        through constructor injection rather than creating them.
        
        Returns:
            AuthenticationManager: Authentication service
        """
        if self._auth_manager is None:
            user_repository = self.get_user_repository()
            password_hasher = self.get_password_hasher()
            session_manager = self.get_session_manager()
            
            # Inject dependencies (DIP in action!)
            self._auth_manager = AuthenticationManager(
                user_repository=user_repository,
                password_hasher=password_hasher,
                session_manager=session_manager
            )
            
            # Create default admin user if no users exist
            if not user_repository.user_exists("admin"):
                try:
                    self._auth_manager.register_user("admin", "admin123")
                    print("Created default admin user: admin/admin123")
                except Exception as exc:
                    print(f"Failed to create default admin: {exc}")
        
        return self._auth_manager
    
    def get_predictor(self):
        """
        Get disease predictor instance (singleton).
        
        Demonstrates SOLID principles:
        - DIP: Returns IPredictor interface, not concrete type
        - SRP: Model loading separated from prediction
        
        Returns:
            IPredictor: Disease prediction service
            
        Raises:
            Exception: If model cannot be loaded
        """
        if self._predictor is None:
            import json
            import torch
            from .prediction import TorchModelLoader, DiseasePredictor
            
            # Load model config
            with open('config/model_config.json', 'r') as f:
                model_config = json.load(f)
            
            # Load class mapping from config (use ALL classes)
            with open(self.class_config_path, 'r') as f:
                class_config = json.load(f)
                class_mapping = {
                    i: name for i, name in enumerate(class_config['classes'])
                }
            
            # Get model path and num_classes from config
            model_path = model_config['model']['model_path']
            num_classes = model_config['model']['num_classes']
            
            # Create model loader (SRP - separate concern)
            device = torch.device(model_config['inference']['device'])
            model_loader = TorchModelLoader(
                model_path=model_path,
                num_classes=num_classes,
                device=device
            )
            
            # Create predictor with injected loader (DIP)
            self._predictor = DiseasePredictor(
                model_loader=model_loader,
                class_mapping=class_mapping,
                device=device
            )
        
        return self._predictor
    
    def get_upload_handler(self):
        """
        Get upload handler instance (singleton).
        
        Returns:
            UploadHandler: File upload handler with validators
        """
        if self._upload_handler is None:
            self._upload_handler = create_default_upload_handler()
        return self._upload_handler
    
    def get_disease_info_provider(self) -> DiseaseInfoProvider:
        """
        Get disease info provider instance (singleton).
        
        Returns:
            DiseaseInfoProvider: Disease information lookup service
        """
        if self._disease_info_provider is None:
            excel_path = "data/Rice & Crop Disease Management.xlsx"
            self._disease_info_provider = DiseaseInfoProvider(excel_path)
        return self._disease_info_provider
    
    # UI Presenter Factory Methods
    
    def get_login_presenter(self):
        """Get login presenter instance."""
        if self._login_presenter is None:
            from .ui_presenters import LoginPresenter
            self._login_presenter = LoginPresenter(
                auth_manager=self.get_auth_manager()
            )
        return self._login_presenter
    
    def get_registration_presenter(self):
        """Get registration presenter instance."""
        if self._registration_presenter is None:
            from .ui_presenters import RegistrationPresenter
            self._registration_presenter = RegistrationPresenter(
                auth_manager=self.get_auth_manager()
            )
        return self._registration_presenter
    
    def get_diagnosis_presenter(self, model_load_error=None):
        """Get diagnosis presenter instance."""
        # Don't cache this one as it depends on model_load_error
        from .ui_presenters import DiagnosisPresenter
        
        predictor = None
        if model_load_error is None:
            try:
                predictor = self.get_predictor()
            except Exception as e:
                model_load_error = e
        
        return DiagnosisPresenter(
            auth_manager=self.get_auth_manager(),
            predictor=predictor,
            upload_handler=self.get_upload_handler(),
            disease_info_provider=self.get_disease_info_provider(),
            model_load_error=model_load_error
        )
    
    def get_home_presenter(self):
        """Get home presenter instance."""
        if self._home_presenter is None:
            from .ui_presenters import HomePresenter
            self._home_presenter = HomePresenter()
        return self._home_presenter
    
    def get_navigation_presenter(self):
        """Get navigation presenter instance."""
        if self._navigation_presenter is None:
            from .ui_presenters import NavigationPresenter
            self._navigation_presenter = NavigationPresenter(
                auth_manager=self.get_auth_manager()
            )
        return self._navigation_presenter
    
    def cleanup(self):
        """
        Cleanup resources (disconnect database, etc.).
        
        Should be called when application shuts down.
        """
        if self._database:
            self._database.disconnect()


# Global container instance (singleton)
_container: Optional[DependencyContainer] = None


def get_container() -> DependencyContainer:
    """
    Get the global dependency container instance.
    
    This ensures a single container is used throughout the application.
    
    Returns:
        DependencyContainer: Global container instance
    """
    global _container
    if _container is None:
        _container = DependencyContainer()
    return _container
