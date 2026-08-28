import os
import gspread


def save_to_google_sheet(sheet_name: str, lead_data: dict) -> tuple[bool, str]:
    """
    Google service-account credentials se spreadsheet mein lead append karta hai.
    credentials.json project folder mein hona chahiye.
    """
    credentials_file = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")

    if not os.path.exists(credentials_file):
        return False, f"{credentials_file} file missing"

    try:
        gc = gspread.service_account(filename=credentials_file)

        try:
            spreadsheet = gc.open(sheet_name)
            worksheet = spreadsheet.sheet1
        except gspread.SpreadsheetNotFound:
            spreadsheet = gc.create(sheet_name)
            worksheet = spreadsheet.sheet1
            worksheet.append_row(
                ["Business Name", "Email", "Website", "Summary", "Email Status"]
            )

        # Agar existing sheet blank ho to header add kar dein.
        if not worksheet.get_all_values():
            worksheet.append_row(
                ["Business Name", "Email", "Website", "Summary", "Email Status"]
            )

        worksheet.append_row(
            [
                lead_data.get("Business Name", ""),
                lead_data.get("Email", ""),
                lead_data.get("Website", ""),
                lead_data.get("Summary", ""),
                lead_data.get("Email Status", ""),
            ]
        )

        return True, "Saved to Google Sheet"

    except Exception as exc:
        return False, str(exc)
