import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Αν αλλάξεις τα δικαιώματα (π.χ. από readonly σε send), διέγραψε το token.json
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_gmail_service():
    creds = None
    # Το token.json αποθηκεύει την έγκριση για να μη ζητάει login κάθε φορά
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('gmail', 'v1', credentials=creds)

def list_recent_emails():
    service = get_gmail_service()
    # Φέρνουμε τα τελευταία 10 μηνύματα
    results = service.users().messages().list(userId='me', maxResults=10).execute()
    messages = results.get('messages', [])

    if not messages:
        print('Δεν βρέθηκαν emails.')
        return

    print("\n--- Τα τελευταία σου Emails ---")
    for msg in messages:
        # Παίρνουμε τις λεπτομέρειες κάθε μηνύματος
        txt = service.users().messages().get(userId='me', id=msg['id']).execute()
        payload = txt['payload']
        headers = payload['headers']

        # Ψάχνουμε το θέμα (Subject)
        subject = [i['value'] for i in headers if i['name'] == 'Subject'][0]
        print(f"📧 Θέμα: {subject}")

if __name__ == '__main__':
    list_recent_emails()