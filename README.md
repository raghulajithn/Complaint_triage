# 📨 Customer Complaint Triage & Routing Agent

## 📘 Overview

The **Customer Complaint Triage & Routing Agent** is an AI-powered automation system designed to **read, analyze, categorize, and route customer complaints** received via email to the appropriate department.  

Built using **CrewAI multi-agent architecture** along with **Gemini LLM (gemini-2.5-flash)**, it employs specialized agents for classification, severity assessment, routing, and response generation — ensuring quick, consistent, and intelligent handling of customer issues.

This solution reduces manual workload, accelerates response times, and ensures every customer complaint is efficiently processed end-to-end.

---

## 🧠 Key Features

- 📩 **Fetches emails** from an inbox via IMAP  
- 🤖 **CrewAI-based agents** for classification, severity scoring, routing, and auto-reply  
- ⚡ **Parallel complaint processing** for faster triage  
- 📊 **Automated routing** to the relevant department/team  
- 💬 **Auto-generated acknowledgment or resolution emails** via SMTP  
- 🗂️ **JSON-based logging** of processed complaints (sender, category, severity, summary)  
- 🖥️ **Interactive Streamlit dashboard** to monitor and control workflow  

---

## 🧩 CrewAI Agent Architecture

| Agent | Role | Description |
|--------|------|-------------|
| 🧩 **Classifier Agent** | Complaint Understanding | Uses LLMs to classify complaints into categories such as Billing, Technical, or Support. |
| 🚨 **Severity Agent** | Priority Assessment | Determines urgency or severity (e.g., High, Medium, Low) based on sentiment and keywords. |
| 🧭 **Routing Agent** | Department Assignment | Routes categorized complaints to the correct department/team automatically. |
| 💬 **Reply Agent** | Response Generation | Drafts acknowledgment or resolution responses and sends them to customers via SMTP. |

---

## 🏗️ System Architecture

| Component | Technology |
|------------|-------------|
| **Frontend** | Streamlit |
| **Backend** | Python |
| **AI Engine** | CrewAI (Classifier, Severity, Routing, Reply Agents) |
| **Email Handling** | IMAP (for reading), SMTP (for sending) |
| **Data Storage** | JSON |
| **Deployment** | Local / Cloud environment |

---

## 🚀 How It Works

### 1. Email Fetching
The system connects to a configured inbox via **IMAP** and retrieves unread emails.

### 2. Complaint Analysis
Fetched emails are analyzed by the **Classifier Agent** and **Severity Agent** to extract key details (category, urgency, tone).

### 3. Categorization & Routing
The **Routing Agent** maps complaints to appropriate departments based on AI predictions.

### 4. Response Generation
The **Reply Agent** drafts and sends a polite acknowledgment or resolution message using **SMTP**.

### 5. Logging & Monitoring
All processed complaints, categories, and responses are logged in **data.json** and visualized on the **Streamlit dashboard**.


