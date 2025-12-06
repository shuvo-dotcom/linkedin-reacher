"""
Email Sender
Sends promotional emails to relevant contacts
"""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict
import time
import random
from datetime import datetime
import config


class EmailSender:
    """Handles sending promotional emails"""
    
    def __init__(self):
        self.smtp_server = config.SMTP_SERVER
        self.smtp_port = config.SMTP_PORT
        self.email_user = config.EMAIL_USER
        self.email_password = config.EMAIL_PASSWORD
        self.sent_count = 0
        self.failed_count = 0
        
    def _create_email(self, contact: Dict, custom_message: str = None) -> MIMEMultipart:
        """Create email message for a contact"""
        msg = MIMEMultipart('alternative')
        msg['From'] = self.email_user
        msg['To'] = contact.get('email', '')
        msg['Subject'] = config.EMAIL_SUBJECT
        
        # Personalize email
        name = contact.get('name', 'there')
        industry = contact.get('industry') or contact.get('company', 'your industry')
        custom_message = custom_message or "I believe we could create something valuable together."
        
        email_body = config.EMAIL_TEMPLATE.format(
            name=name.split()[0] if name else 'there',
            industry=industry,
            custom_message=custom_message,
            your_name=self.email_user.split('@')[0]  # Use email username as name
        )
        
        msg.attach(MIMEText(email_body, 'plain'))
        
        return msg
    
    def send_email(self, contact: Dict, custom_message: str = None) -> bool:
        """Send email to a single contact"""
        if not contact.get('email') or not contact.get('email_validated'):
            print(f"Skipping {contact.get('name')} - no valid email")
            return False
        
        try:
            # Create email
            msg = self._create_email(contact, custom_message)
            
            # Create secure connection
            context = ssl.create_default_context()
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls(context=context)
                server.login(self.email_user, self.email_password)
                
                # Send email
                server.send_message(msg)
                
                self.sent_count += 1
                print(f"✓ Email sent to {contact.get('name')} ({contact.get('email')})")
                
                # Rate limiting - random delay between emails
                delay = random.uniform(2, 5)
                time.sleep(delay)
                
                return True
                
        except Exception as e:
            self.failed_count += 1
            print(f"✗ Failed to send email to {contact.get('name')}: {str(e)}")
            return False
    
    def send_bulk_emails(self, contacts: List[Dict], custom_message: str = None, 
                        max_emails: int = None, delay_range: tuple = (2, 5)) -> Dict:
        """
        Send emails to multiple contacts with rate limiting
        
        Args:
            contacts: List of contacts to email
            custom_message: Custom message to include in emails
            max_emails: Maximum number of emails to send (None for all)
            delay_range: Tuple of (min, max) delay between emails in seconds
        
        Returns:
            Dictionary with sending statistics
        """
        if not self.email_user or not self.email_password:
            print("Email credentials not configured. Please set EMAIL_USER and EMAIL_PASSWORD in .env")
            return {
                'sent': 0,
                'failed': 0,
                'total': len(contacts)
            }
        
        print(f"\nStarting bulk email send to {len(contacts)} contacts...")
        print(f"Rate limiting: {delay_range[0]}-{delay_range[1]} seconds between emails\n")
        
        contacts_to_email = contacts[:max_emails] if max_emails else contacts
        
        for i, contact in enumerate(contacts_to_email):
            print(f"[{i+1}/{len(contacts_to_email)}] ", end='')
            self.send_email(contact, custom_message)
        
        print(f"\n\nEmail sending complete!")
        print(f"Sent: {self.sent_count}")
        print(f"Failed: {self.failed_count}")
        print(f"Total: {len(contacts_to_email)}")
        
        return {
            'sent': self.sent_count,
            'failed': self.failed_count,
            'total': len(contacts_to_email)
        }

