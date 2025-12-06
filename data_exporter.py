"""
Data Exporter
Exports contact data to Excel/CSV files
"""
import pandas as pd
import os
from typing import List, Dict
from datetime import datetime
import config


class DataExporter:
    """Exports contact data to various formats"""
    
    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or config.OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
    
    def export_to_excel(self, contacts: List[Dict], filename: str = None) -> str:
        """Export contacts to Excel file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"linkedin_contacts_{timestamp}.xlsx"
        
        # If filename doesn't end with .xlsx, add it
        if not filename.endswith('.xlsx'):
            filename = f"{filename}.xlsx"
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Convert to DataFrame
        df = pd.DataFrame(contacts)
        
        # Reorder columns for better readability
        preferred_order = [
            'name', 'email', 'title', 'company', 'location', 
            'industry', 'profile_url', 'mutual_connections',
            'relevance_score', 'is_relevant', 'email_validated'
        ]
        
        # Only include columns that exist
        columns = [col for col in preferred_order if col in df.columns]
        columns.extend([col for col in df.columns if col not in columns])
        
        df = df[columns]
        
        # Write to Excel
        df.to_excel(filepath, index=False, engine='openpyxl')
        
        print(f"Data exported to: {filepath}")
        return filepath
    
    def export_to_csv(self, contacts: List[Dict], filename: str = None) -> str:
        """Export contacts to CSV file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"linkedin_contacts_{timestamp}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        df = pd.DataFrame(contacts)
        df.to_csv(filepath, index=False)
        
        print(f"Data exported to: {filepath}")
        return filepath
    
    def export_relevant_only(self, contacts: List[Dict], filename: str = None) -> str:
        """Export only relevant contacts to Excel"""
        relevant = [c for c in contacts if c.get('is_relevant', False)]
        
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"relevant_contacts_{timestamp}.xlsx"
        
        return self.export_to_excel(relevant, filename)

