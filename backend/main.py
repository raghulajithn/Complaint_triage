import os
import json
import pandas as pd
from fastapi import FastAPI
from backend import fetch_emails, agents
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Ensure folders exist
OUTPUT_FOLDER = "output"
DATA_FOLDER = "data"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(DATA_FOLDER, exist_ok=True)

CSV_FILE = os.path.join(DATA_FOLDER, "complaints.csv")

# Initialize CSV if not exists
if not os.path.exists(CSV_FILE):
    pd.DataFrame(
        columns=[
            "customer_name",
            "channel",
            "complaint_text",
            "category",
            "severity",
            "routed_team",
            "reply_text",
        ]
    ).to_csv(CSV_FILE, index=False)

app = FastAPI(title="Customer Complaint Triage Agent (CSV + Reply Agent)")

# ----------------- Helper Functions -----------------


def send_email(to_email, subject, body):
    EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
    msg = MIMEMultipart()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)


def safe_process_complaint(complaint_text):
    try:
        processed = agents.process_complaint(complaint_text)
        tasks_output = getattr(processed, "tasks_output", [])

        category = (
            tasks_output[0].raw.strip()
            if len(tasks_output) > 0 and hasattr(tasks_output[0], "raw")
            else "Unknown"
        )
        severity = (
            tasks_output[1].raw.strip()
            if len(tasks_output) > 1 and hasattr(tasks_output[1], "raw")
            else "Unknown"
        )
        routed_team = (
            tasks_output[2].raw.strip()
            if len(tasks_output) > 2 and hasattr(tasks_output[2], "raw")
            else "General Support"
        )
        reply_text ="Thank you for your complaint. We will get back to you shortly."

        return {
            "category": category,
            "severity": severity,
            "routed_team": routed_team,
            "reply_text": reply_text,
        }

    except Exception as e:
        return {
            "category": "Unknown",
            "severity": "Unknown",
            "routed_team": "General Support",
            "reply_text": "Thank you for your complaint. We will get back to you shortly.",
            "error": str(e),
        }


def send_acknowledgement_if_needed(complaint_data, customer_email):
    if not customer_email:
        print(
            f"No email provided for {complaint_data['customer_name']}, skipping reply."
        )
        return
    try:
        send_email(
            to_email=customer_email,
            subject="Re: Your Complaint",
            body=complaint_data["reply_text"],
        )
    except Exception as e:
        print(f"Error sending reply to {customer_email}: {e}")


def escalate_if_high_severity(complaint_data):
    if complaint_data["severity"] in ["High", "Urgent"]:
        try:
            alert_email = os.getenv("ALERT_EMAIL", "raghulajithn@gmail.com")
            body = f"""
High severity complaint received:

Customer: {complaint_data['customer_name']}
Channel: {complaint_data['channel']}
Complaint: {complaint_data['complaint_text']}
Category: {complaint_data['category']}
Severity: {complaint_data['severity']}
Routed Team: {complaint_data['routed_team']}
"""
            send_email(
                to_email=alert_email,
                subject=f"High Severity Complaint: {complaint_data['customer_name']}",
                body=body,
            )
        except Exception as e:
            print(f"Error sending escalation alert: {e}")


# ----------------- API Endpoints -----------------


@app.post("/process_emails/")
def process_emails():
    all_complaints = fetch_emails.fetch_emails_to_list()
    results = []

    for complaint in all_complaints:
        try:
            customer_email = complaint.get("email")
            if not customer_email:
                import re

                match = re.search(r"<(.+?)>", complaint["complaint_text"])
                customer_email = match.group(1) if match else None

            processed = safe_process_complaint(complaint["complaint_text"])

            complaint_data = {
                "customer_name": complaint["customer_name"],
                "channel": complaint["channel"],
                "complaint_text": complaint["complaint_text"],
                "email": customer_email,
                "category": processed["category"],
                "severity": processed["severity"],
                "routed_team": processed["routed_team"],
                "reply_text": processed["reply_text"],
            }

            # Append to CSV
            df_existing = pd.read_csv(CSV_FILE)
            df_existing = pd.concat(
                [df_existing, pd.DataFrame([complaint_data])], ignore_index=True
            )
            df_existing.to_csv(CSV_FILE, index=False)

            # Store JSON in output folder
            file_name = f"{complaint['customer_name'].replace(' ', '_')}_{len(os.listdir(OUTPUT_FOLDER))+1}.json"
            with open(os.path.join(OUTPUT_FOLDER, file_name), "w") as f:
                json.dump(complaint_data, f, indent=4)

            # Send reply email
            if customer_email:
                send_acknowledgement_if_needed(complaint_data, customer_email)

            # Escalate if high severity
            escalate_if_high_severity(complaint_data)

            results.append(complaint_data)
        except Exception as e:
            results.append(
                {"customer_name": complaint["customer_name"], "error": str(e)}
            )

    return {"processed_count": len(results), "results": results}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
