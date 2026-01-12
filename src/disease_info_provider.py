"""
Disease Information Provider Module

This module provides a service to load and provide disease management
information from the Excel file for display on the diagnosis page.

SOLID Principles Applied:
- SRP: Single responsibility - disease info loading and lookup
- OCP: Can be extended with additional data sources
- DIP: Can be injected into presenters as a dependency
"""

import pandas as pd
from typing import Optional, Dict, Any
import os


class DiseaseInfoProvider:
    """
    Provider for disease management information from Excel file.
    
    Loads disease data from Excel and provides lookup methods
    to retrieve information for predicted diseases.
    """
    
    # Mapping from class_names.json to Excel disease names
    NAME_MAPPING = {
        "Ascochyta blight": "Ascochyta Blight",
        "Bacterial Leaf Blight": "Bacterial Leaf Blight",
        "Brown Spot": "Brown Spot",
        "DOWNY_MILDEW_LEAF": "Downy Mildew",
        "Healthy Rice Leaf": "Healthy Rice Leaf",
        "LEAFMINNER_LEAF": "Leafminer",
        "Leaf scald": "Leaf Scald",
        "Sheath Blight": "Sheath Blight",
        "powdery mildew": "Powdery Mildew"
    }
    
    def __init__(self, excel_path: str):
        """
        Initialize the disease info provider.
        
        Args:
            excel_path: Path to the Excel file containing disease information
        """
        self.excel_path = excel_path
        self._disease_data: Dict[str, Dict[str, Any]] = {}
        self._load_data()
    
    def _load_data(self) -> None:
        """Load disease data from Excel file."""
        try:
            if not os.path.exists(self.excel_path):
                print(f"Warning: Disease info Excel file not found: {self.excel_path}")
                return
            
            df = pd.read_excel(self.excel_path, engine='openpyxl')
            
            # Convert to dictionary keyed by disease name
            for _, row in df.iterrows():
                disease_name = row['Disease']
                self._disease_data[disease_name] = {
                    'disease': disease_name,
                    'causal_organism': row.get('Causal Organism', 'N/A'),
                    'occurrence': row.get('Occurrence and Distribution', 'N/A'),
                    'favourable_conditions': row.get('Favourable Conditions', 'N/A'),
                    'symptoms': row.get('Symptoms', 'N/A'),
                    'management_cultural': row.get('Management - Cultural Practices', 'N/A'),
                    'management_resistance': row.get('Management - Host Plant Resistance', 'N/A'),
                    'management_biological': row.get('Management - Biological Control', 'N/A'),
                    'management_chemical': row.get('Management - Chemical & Fertilizers', 'N/A')
                }
            
            print(f"Loaded disease info for {len(self._disease_data)} diseases")
            
        except Exception as e:
            print(f"Error loading disease info: {e}")
    
    def get_disease_info(self, predicted_disease: str) -> Optional[Dict[str, Any]]:
        """
        Get disease information for a predicted disease.
        
        Args:
            predicted_disease: The disease name from model prediction
            
        Returns:
            Dictionary with disease information or None if not found
        """
        # Map the predicted disease name to Excel disease name
        excel_name = self.NAME_MAPPING.get(predicted_disease, predicted_disease)
        
        # Try exact match first
        if excel_name in self._disease_data:
            return self._disease_data[excel_name]
        
        # Try case-insensitive match
        for disease_name, info in self._disease_data.items():
            if disease_name.lower() == excel_name.lower():
                return info
        
        # Try partial match
        for disease_name, info in self._disease_data.items():
            if excel_name.lower() in disease_name.lower() or disease_name.lower() in excel_name.lower():
                return info
        
        return None
    
    def get_all_diseases(self) -> list:
        """Get list of all disease names in the database."""
        return list(self._disease_data.keys())
    
    def is_healthy(self, disease_name: str) -> bool:
        """Check if the predicted class indicates a healthy plant."""
        return 'healthy' in disease_name.lower()
