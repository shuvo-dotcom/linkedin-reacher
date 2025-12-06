"""
CSV Data Reader
Reads LinkedIn exported data from CSV files
"""
import csv
import os
from typing import List, Dict, Optional
import pandas as pd


class CSVDataReader:
    """Reads and processes LinkedIn exported CSV data"""
    
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self.contacts: List[Dict] = []
    
    def load_connections(self) -> List[Dict]:
        """
        Load connections from LinkedIn Connections.csv export
        
        Returns:
            List of contact dictionaries
        """
        if not os.path.exists(self.csv_path):
            raise FileNotFoundError(f"Connections CSV file not found: {self.csv_path}")
        
        print(f"Loading connections from {self.csv_path}...")
        
        contacts = []
        
        try:
            # Read CSV file
            with open(self.csv_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
                # Find the header row (starts with "First Name")
                header_line_idx = None
                for i, line in enumerate(lines):
                    if 'First Name' in line and 'Last Name' in line:
                        header_line_idx = i
                        break
                
                if header_line_idx is None:
                    raise ValueError("Could not find header row in CSV file")
                
                # Read from header line onwards
                f.seek(0)
                for _ in range(header_line_idx):
                    next(f)
                
                reader = csv.DictReader(f)
                
                for row in reader:
                    # Skip empty rows
                    if not row.get('First Name') and not row.get('Last Name'):
                        continue
                    
                    # Build contact dictionary
                    first_name = row.get('First Name', '').strip()
                    last_name = row.get('Last Name', '').strip()
                    full_name = f"{first_name} {last_name}".strip()
                    
                    contact = {
                        'name': full_name,
                        'first_name': first_name,
                        'last_name': last_name,
                        'profile_url': row.get('URL', '').strip(),
                        'email': row.get('Email Address', '').strip(),
                        'company': row.get('Company', '').strip(),
                        'title': row.get('Position', '').strip(),
                        'connected_on': row.get('Connected On', '').strip(),
                        'location': '',  # Not in CSV
                        'mutual_connections': 0,  # Not in CSV
                        'email_validated': bool(row.get('Email Address', '').strip()),
                        'email_source': 'linkedin_export' if row.get('Email Address', '').strip() else 'none'
                    }
                    
                    # Only add if we have at least a name
                    if contact['name']:
                        contacts.append(contact)
            
            print(f"Loaded {len(contacts)} contacts from CSV")
            
            # Show statistics
            emails_in_csv = sum(1 for c in contacts if c.get('email'))
            print(f"  - Contacts with emails in CSV: {emails_in_csv}")
            print(f"  - Contacts without emails: {len(contacts) - emails_in_csv}")
            
            self.contacts = contacts
            return contacts
            
        except Exception as e:
            print(f"Error reading CSV file: {str(e)}")
            raise
    
    def get_contacts_without_emails(self) -> List[Dict]:
        """Get contacts that don't have email addresses"""
        return [c for c in self.contacts if not c.get('email')]
    
    def get_contacts_with_emails(self) -> List[Dict]:
        """Get contacts that already have email addresses"""
        return [c for c in self.contacts if c.get('email')]

