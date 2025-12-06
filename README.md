# LinkedIn Contact Reacher

A system to process LinkedIn exported contacts, extract emails, analyze relevance, and send promotional emails.

## ⚠️ Important Disclaimer

This tool is for educational purposes. Ensure compliance with LinkedIn's Terms of Service and email regulations (CAN-SPAM, GDPR). Use responsibly and at your own risk.

## Features

- **CSV-based processing**: Works with LinkedIn data exports (no scraping needed)
- Email extraction and validation
- Relevance scoring for contacts
- Promotional email sending
- Optional browser-based email extraction (for specific contacts)

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Install Playwright browsers:
```bash
playwright install chromium
```

3. Create a `.env` file with your email configuration:
```
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

## Usage

### Step 1: Export Your LinkedIn Data

1. Go to LinkedIn Settings → Data Privacy → Get a copy of your data
2. Select "Connections" and export
3. Download and extract the ZIP file
4. Locate the `Connections.csv` file

### Step 2: Run the Application

**Basic Usage:**

```bash
# Process CSV data only (no email extraction)
python main.py --csv-path 1/Connections.csv

# Extract emails for contacts without them
python main.py --csv-path 1/Connections.csv --extract-emails

# Use browser for profile visits (only for Dante Powell)
python main.py --csv-path 1/Connections.csv --extract-emails --use-browser

# Extract emails and send promotional emails
python main.py --csv-path 1/Connections.csv --extract-emails --send-emails

# Interactive mode
python run.py
```

The CSV-based system will:
1. Load contacts from your exported Connections.csv
2. Extract emails for contacts without them (optional)
3. Score contacts for relevance
4. Export data to Excel/CSV
5. Optionally send promotional emails to relevant contacts

## Configuration

Edit `config.py` to customize:
- Relevance scoring criteria
- Email templates
- Rate limiting delays
- Extraction parameters

## Important Notes

### Email Extraction Limitations
LinkedIn rarely displays emails directly on profiles. The system uses multiple methods:
1. Direct extraction from profile pages (when available)
2. Email pattern detection in profile text
3. Email generation based on name/company (requires verification)

**Note**: Generated emails are guesses and should be verified before sending.

### Anti-Bot Measures
The system includes:
- Stealth browser automation
- Human-like delays and scrolling
- Realistic browser fingerprints
- Rate limiting

However, LinkedIn actively detects automation. Use with caution and:
- Don't extract too many contacts at once
- Use reasonable delays between actions
- Monitor for LinkedIn security challenges

### Email Sending
Before sending emails:
- Ensure you have proper SMTP credentials
- Use an app-specific password for Gmail
- Review the email template in `config.py`
- Start with a small batch to test
- Comply with CAN-SPAM and GDPR regulations

## Project Structure

```
linkedin-reacher/
├── main.py                 # Main CSV-based application
├── csv_reader.py           # CSV data reader
├── csv_email_extractor.py  # CSV-based email extraction
├── main.py                 # Legacy scraping application
├── linkedin_login.py       # LinkedIn login handler (for browser mode)
├── contact_extractor.py   # Legacy contact extraction
├── email_extractor.py      # Legacy email extraction
├── relevance_scorer.py    # Relevance scoring system
├── email_sender.py         # Email sending functionality
├── data_exporter.py        # Data export to Excel/CSV
├── config.py               # Configuration settings
└── requirements.txt        # Python dependencies
```

