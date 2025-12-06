"""
Configuration settings for LinkedIn Contact Reacher
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Email Configuration
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
EMAIL_USER = os.getenv('EMAIL_USER', '')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')

# LinkedIn Configuration
LINKEDIN_BASE_URL = "https://www.linkedin.com"
LINKEDIN_MY_NETWORK_URL = "https://www.linkedin.com/mynetwork/"
LINKEDIN_CONNECTIONS_URL = "https://www.linkedin.com/mynetwork/invite-connect/connections/"

# Anti-Bot Configuration
MIN_DELAY = 2  # Minimum delay between actions (seconds)
MAX_DELAY = 5  # Maximum delay between actions (seconds)
SCROLL_DELAY = 1  # Delay after scrolling
PAGE_LOAD_WAIT = 3  # Wait time for page loads

# Relevance Scoring Weights
RELEVANCE_WEIGHTS = {
    'has_email': 30,
    'has_company': 20,
    'has_position': 15,
    'recent_activity': 10,
    'mutual_connections': 15,
    'industry_match': 10
}

# Email Configuration
EMAIL_SUBJECT = "Exciting Opportunity - Let's Connect!"
EMAIL_TEMPLATE = """
Hi {name},

I hope this message finds you well. I came across your profile on LinkedIn and was impressed by your background in {industry}.

I wanted to reach out because I believe there might be a great opportunity for collaboration. {custom_message}

Would you be open to a brief conversation to explore how we might work together?

Best regards,
{your_name}
"""

# Extraction Settings
MAX_CONTACTS_TO_EXTRACT = 500  # Limit to avoid detection
CONTACTS_PER_PAGE = 20
MAX_RETRIES = 3

# Output Settings
OUTPUT_DIR = "contacts_data"
EXCEL_FILENAME = "linkedin_contacts.xlsx"

