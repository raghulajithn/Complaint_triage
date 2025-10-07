import imapclient
import pyzmail
import os
from dotenv import load_dotenv

load_dotenv()

EMAIL = os.getenv("EMAIL_ADDRESS")
PASSWORD = os.getenv("EMAIL_PASSWORD")  # App password recommended


def fetch_emails_to_list():
    imap_server = imapclient.IMAPClient("imap.gmail.com", ssl=True)
    imap_server.login(EMAIL, PASSWORD)

    # Open INBOX in write mode
    imap_server.select_folder("INBOX", readonly=False)

    # Fetch only unseen mails
    UIDs = imap_server.search(["UNSEEN"])
    complaints = []

    print(f"📩 Found {len(UIDs)} unseen emails.")

    for uid in UIDs:
        raw_message = imap_server.fetch([uid], ["BODY[]", "FLAGS"])
        message = pyzmail.PyzMessage.factory(raw_message[uid][b"BODY[]"])
        from_name = message.get_addresses("from")[0][0]
        from_email = message.get_addresses("from")[0][1]

        if message.text_part:
            body = message.text_part.get_payload().decode(message.text_part.charset)
        elif message.html_part:
            body = message.html_part.get_payload().decode(message.html_part.charset)
        else:
            body = ""

        complaints.append(
            {
                "customer_name": from_name if from_name else from_email,
                "email": from_email,
                "channel": "Email",
                "complaint_text": body.strip(),
            }
        )

        # ✅ Mark the email as seen
        imap_server.add_flags(uid, ["\\Seen"])
        print(f"✅ Marked email from {from_email} as seen (UID {uid})")

    # ✅ Commit changes
    imap_server.expunge()
    imap_server.logout()

    print("✅ All emails processed and marked as seen.")
    return complaints
