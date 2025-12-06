"""
CSV-based Email Extractor
Extracts emails for contacts from CSV data using various methods
"""
import re
import asyncio
from typing import List, Dict, Optional
from email_validator import validate_email, EmailNotValidError
from playwright.async_api import Page
import config


class CSVEmailExtractor:
    """Extracts emails for contacts from CSV data"""
    
    def __init__(self, page: Page = None):
        self.page = page
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        )
    
    async def extract_emails_from_contacts(self, contacts: List[Dict]) -> List[Dict]:
        """
        Extract emails for contacts that don't have them yet
        Only visits profiles for "Dante Powell"
        """
        # Separate contacts with and without emails
        contacts_with_emails = [c for c in contacts if c.get('email')]
        contacts_without_emails = [c for c in contacts if not c.get('email')]
        
        print(f"\nProcessing {len(contacts)} contacts:")
        print(f"  - Already have emails: {len(contacts_with_emails)}")
        print(f"  - Need email extraction: {len(contacts_without_emails)}")
        
        # Process contacts without emails
        for i, contact in enumerate(contacts_without_emails):
            contact_name = contact.get('name', 'Unknown')
            print(f"\nProcessing contact {i+1}/{len(contacts_without_emails)}: {contact_name}")
            
            # Try to find email
            email = await self._find_email(contact)
            
            if email:
                contact['email'] = email
                contact['email_validated'] = self._validate_email(email)
                if 'email_source' not in contact:
                    contact['email_source'] = 'extracted'
                print(f"  ✓ Found email: {email}")
            else:
                contact['email'] = ''
                contact['email_validated'] = False
                if 'email_source' not in contact:
                    contact['email_source'] = 'none'
                print(f"  ✗ No email found")
            
            # Rate limiting
            if (i + 1) % 5 == 0 and self.page:
                await asyncio.sleep(config.MIN_DELAY)
        
        # Combine all contacts
        all_contacts = contacts_with_emails + contacts_without_emails
        
        emails_found = sum(1 for c in all_contacts if c.get('email'))
        print(f"\nTotal contacts with emails: {emails_found}/{len(all_contacts)}")
        
        return all_contacts
    
    async def _find_email(self, contact: Dict) -> Optional[str]:
        """Try multiple methods to find email for a contact"""
        
        # Method 1: Check if email already in contact data
        if contact.get('email'):
            return contact['email']
        
        # Method 2: Try to extract from profile page
        # ONLY visit profiles for "Dante Powell" (testing condition)
        contact_name = contact.get('name', '').strip()
        if contact.get('profile_url') and contact_name == "Dante Powell" and self.page:
            print(f"  → Visiting profile for {contact_name}...")
            email = await self._extract_from_profile(contact['profile_url'])
            if email:
                return email
        elif contact.get('profile_url') and contact_name == "Dante Powell" and not self.page:
            print(f"  → Cannot visit profile (no browser page available)")
        elif contact.get('profile_url'):
            print(f"  → Skipping profile visit for {contact_name} (only visiting Dante Powell)")
        
        # Method 3: Generate potential email based on name and company
        # NOTE: These are guesses and should be verified before use
        email = self._generate_potential_email(contact)
        if email and self._validate_email(email):
            # Mark as unverified (generated emails are guesses)
            contact['email_source'] = 'generated'
            return email
        
        return None
    
    async def _extract_from_profile(self, profile_url: str) -> Optional[str]:
        """Extract email from LinkedIn profile page"""
        if not self.page:
            return None
            
        try:
            await self.page.goto(profile_url, wait_until='networkidle')
            await asyncio.sleep(config.MIN_DELAY)
            
            # Look for mailto links
            mailto_links = await self.page.query_selector_all('a[href^="mailto:"]')
            for link in mailto_links:
                href = await link.get_attribute('href')
                if href:
                    email = href.replace('mailto:', '').strip()
                    if self._validate_email(email):
                        return email
            
            # Look for email in page text (rare, but sometimes visible)
            page_text = await self.page.inner_text('body')
            emails = self.email_pattern.findall(page_text)
            
            for email in emails:
                # Filter out LinkedIn's own emails
                if 'linkedin.com' not in email.lower() and self._validate_email(email):
                    return email
            
        except Exception as e:
            print(f"  Error extracting from profile: {str(e)}")
        
        return None
    
    def _generate_potential_email(self, contact: Dict) -> Optional[str]:
        """
        Generate potential email based on name and company
        This is a guess and should be verified before use
        """
        name = contact.get('name', '').strip()
        company = contact.get('company', '').strip()
        
        if not name or not company:
            return None
        
        # Extract first and last name
        name_parts = name.split()
        if len(name_parts) < 2:
            return None
        
        first_name = name_parts[0].lower()
        last_name = name_parts[-1].lower()
        
        # Extract company domain (simplified)
        # In reality, you'd need a company domain database
        company_domain = company.lower().replace(' ', '').replace('.', '').replace(',', '')
        
        # Common email patterns
        patterns = [
            f"{first_name}.{last_name}@{company_domain}.com",
            f"{first_name}{last_name}@{company_domain}.com",
            f"{first_name}@{company_domain}.com",
            f"{first_name[0]}{last_name}@{company_domain}.com",
        ]
        
        # Return first pattern (you'd want to verify these)
        return patterns[0] if patterns else None
    
    def _validate_email(self, email: str) -> bool:
        """Validate email format and domain"""
        if not email:
            return False
        
        try:
            # Validate email format
            validation = validate_email(email, check_deliverability=False)
            return True
        except EmailNotValidError:
            return False
    
    def filter_valid_emails(self, contacts: List[Dict], include_generated: bool = False) -> List[Dict]:
        """
        Filter contacts to only those with valid emails
        
        Args:
            contacts: List of contacts
            include_generated: If False, exclude generated emails (unverified guesses)
        """
        filtered = []
        for contact in contacts:
            if contact.get('email') and contact.get('email_validated', False):
                # Skip generated emails unless explicitly included
                if not include_generated and contact.get('email_source') == 'generated':
                    continue
                filtered.append(contact)
        return filtered

