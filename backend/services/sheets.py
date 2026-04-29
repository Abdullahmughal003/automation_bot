import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
import datetime
from backend.utils.config import config

class GoogleSheetsService:
    def __init__(self):
        self.scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        self.client = None
        self.sheet = None
        
    def _connect(self):
        if not os.path.exists(config.GOOGLE_SERVICE_ACCOUNT_FILE):
            return False
            
        try:
            creds = ServiceAccountCredentials.from_json_keyfile_name(config.GOOGLE_SERVICE_ACCOUNT_FILE, self.scope)
            self.client = gspread.authorize(creds)
            self.spreadsheet = self.client.open(config.GOOGLE_SHEET_NAME)
            return True
        except Exception as e:
            print(f"Error connecting to Google Sheets: {e}")
            return False

    def _get_worksheet(self, path: str):
        if not self._connect():
            return None
            
        sheet_map = {
            "A": "Qualified (Path A)",
            "B": "Nurture (Path B)",
            "C": "Disqualified (Path C)"
        }
        target_name = sheet_map.get(path, "General Leads")
        
        try:
            return self.spreadsheet.worksheet(target_name)
        except gspread.exceptions.WorksheetNotFound:
            # Create the sheet if it doesn't exist
            # Initial headers for the new sheet
            headers = [
                "Timestamp", "Name", "Email", "Company", "Industry", 
                "Revenue", "Bottleneck", "Leadership", "Urgency", 
                "Problem Pattern", "Decision Maker"
            ]
            new_sheet = self.spreadsheet.add_worksheet(title=target_name, rows="1000", cols="20")
            new_sheet.append_row(headers)
            return new_sheet

    def save_lead(self, lead_data: dict, transcript: str):
        path = lead_data.get("routing_path", "C")
        worksheet = self._get_worksheet(path)
        
        if not worksheet:
            print(f"MOCK SAVE (No Connection): {lead_data}")
            return

        try:
            # Exactly 11 variables as requested
            row = [
                str(datetime.datetime.now()),
                lead_data.get("name", "N/A"),
                lead_data.get("email", "N/A"),
                lead_data.get("company", "N/A"),
                lead_data.get("industry", "N/A"),
                lead_data.get("revenue", "N/A"),
                lead_data.get("bottleneck", "N/A"),
                lead_data.get("leadership", "N/A"),
                lead_data.get("urgency", "N/A"),
                lead_data.get("problem_pattern", "N/A"),
                str(lead_data.get("decision_maker", "Unknown"))
            ]
            worksheet.append_row(row)
        except Exception as e:
            print(f"Error saving to worksheet {path}: {e}")

sheets_service = GoogleSheetsService()
