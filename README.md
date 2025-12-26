# ElevenLabs Voice Agent - Doctor Appointment Booking System

A complete AI-powered voice agent for booking doctor appointments. Built to learn ElevenLabs features including **Tool Calling**, **Webhooks**, **Client Tools**, **Knowledge Base**, and **System Prompts**.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Features](#features)
3. [Project Structure](#project-structure)
4. [Prerequisites](#prerequisites)
5. [Step 1: Install Dependencies](#step-1-install-dependencies)
6. [Step 2: Start the Backend Server](#step-2-start-the-backend-server)
7. [Step 3: Expose Server to Internet](#step-3-expose-server-to-internet)
8. [Step 4: Create ElevenLabs Agent](#step-4-create-elevenlabs-agent)
9. [Step 5: Configure System Prompt](#step-5-configure-system-prompt)
10. [Step 6: Add Webhook Tools](#step-6-add-webhook-tools)
11. [Step 7: Add Client Tools](#step-7-add-client-tools)
12. [Step 8: Upload Knowledge Base](#step-8-upload-knowledge-base)
13. [Step 9: Get Your Agent ID](#step-9-get-your-agent-id)
14. [Step 10: Update Frontend with Agent ID](#step-10-update-frontend-with-agent-id)
15. [Step 11: Test the Agent](#step-11-test-the-agent)
16. [API Endpoints Reference](#api-endpoints-reference)
17. [Troubleshooting](#troubleshooting)

---

## Project Overview

This project creates a voice-enabled appointment booking system where:
- Users can **talk** to an AI receptionist to book appointments
- Users can also use an **online form** to book appointments
- All bookings are saved to an **Excel file** with patient name and email
- The agent checks **real-time availability** before booking

---

## Features

| Feature | Description |
|---------|-------------|
| Voice Conversation | Talk to AI agent using ElevenLabs Conversational AI |
| Webhook Tools | Server-side tools that read/write to Excel |
| Client Tools | Browser-side tools (notifications, get time) |
| Knowledge Base | Clinic information the agent can reference |
| Online Form | Alternative web form for booking |
| Real-time Availability | Checks Excel for available slots |

---

## Project Structure

```
elevenlabs/
├── main.py                 # FastAPI backend server
├── appointments.xlsx       # Excel file with appointment data
├── requirements.txt        # Python dependencies
├── system_prompt.txt       # Agent personality & instructions
├── knowledge_base.txt      # Clinic info for knowledge base
├── tools.txt               # Tool configuration reference
├── README.md               # This file
├── static/
│   └── css/
│       └── style.css       # Frontend styling
└── templates/
    ├── index.html          # Voice assistant page
    └── form.html           # Online booking form page
```

---

## Prerequisites

Before starting, make sure you have:

- [ ] Python 3.10 or higher installed
- [ ] An ElevenLabs account (https://elevenlabs.io)
- [ ] ngrok installed (https://ngrok.com) OR localtunnel
- [ ] The Excel file closed (not open in Excel)

---

## Step 1: Install Dependencies

Open terminal in the project folder and run:

```bash
cd c:\Users\muhammadhudaib\Desktop\elevenlabs
pip install -r requirements.txt
```

This installs:
- FastAPI (web framework)
- Uvicorn (server)
- Pandas (Excel handling)
- Openpyxl (Excel file support)

---

## Step 2: Start the Backend Server

```bash
python main.py
```

You should see:
```
Starting Appointment Booking API...
API Docs: http://localhost:8000/docs
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Test it:**
- Open http://localhost:8000 → Voice Assistant page
- Open http://localhost:8000/form → Booking Form page
- Open http://localhost:8000/docs → API documentation

---

## Step 3: Expose Server to Internet

ElevenLabs needs to reach your server from the internet. Use ngrok:

**Option A: ngrok (Recommended)**
```bash
ngrok http 8000
```

You'll get a URL like: `https://abc123.ngrok-free.app`

**Option B: localtunnel**
```bash
npx localtunnel --port 8000
```

**IMPORTANT:** Copy your ngrok URL - you'll need it for tool configuration!

---

## Step 4: Create ElevenLabs Agent

1. Go to https://elevenlabs.io
2. Log in to your account
3. Click **Conversational AI** in the left sidebar
4. Click **Create Agent** button
5. Choose **Blank Template**
6. Give it a name: "HealthFirst Receptionist"
7. Select a voice (recommended: "Rachel" or "Sarah" for professional tone)
8. Click **Create**

---

## Step 5: Configure System Prompt

1. In your agent settings, find **System Prompt** section
2. Copy the entire content from `system_prompt.txt`
3. Paste it into the System Prompt field
4. Click **Save**

The system prompt tells the agent:
- Its personality (friendly receptionist)
- Available doctors and their specialties
- Conversation flow (greeting → doctor → date → time → patient info → confirm → book)
- Important rules (always confirm before booking)

---

## Step 6: Add Webhook Tools

Add these 3 webhook tools in ElevenLabs:

### Tool 1: get_doctors

1. Go to **Tools** section in your agent
2. Click **Add Tool**
3. Select **Webhook**
4. Configure:

| Field | Value |
|-------|-------|
| Name | `get_doctors` |
| Description | `Get list of available doctors and their specializations` |
| Method | `GET` |
| URL | `https://YOUR_NGROK_URL/doctors` |

5. Parameters: None (leave empty)
6. Click **Save**

---

### Tool 2: check_availability

1. Click **Add Tool** → **Webhook**
2. Configure:

| Field | Value |
|-------|-------|
| Name | `check_availability` |
| Description | `Check available appointment slots for a doctor on a specific date` |
| Method | `POST` |
| URL | `https://YOUR_NGROK_URL/availability` |

3. Add Parameters (click + for each):

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `doctor_name` | string | No | Doctor's name like "Dr Smith" |
| `doctor_type` | string | No | Specialty like "Cardiologist" |
| `date` | string | **Yes** | Date in YYYY-MM-DD format |

4. Click **Save**

---

### Tool 3: book_appointment

1. Click **Add Tool** → **Webhook**
2. Configure:

| Field | Value |
|-------|-------|
| Name | `book_appointment` |
| Description | `Book an appointment after collecting all patient details` |
| Method | `POST` |
| URL | `https://YOUR_NGROK_URL/book` |

3. Add Parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `doctor_name` | string | **Yes** | Doctor's name |
| `date` | string | **Yes** | Date in YYYY-MM-DD format |
| `start_time` | string | **Yes** | Time in HH:MM format like "09:00" |
| `patient_name` | string | **Yes** | Patient's full name |
| `patient_email` | string | **Yes** | Patient's email address |

4. Click **Save**

---

## Step 7: Add Client Tools

Client tools run JavaScript in the user's browser. Add these 2 tools:

### Tool 4: show_notification

1. Click **Add Tool**
2. Select **Client** (not Webhook!)
3. Configure:

| Field | Value |
|-------|-------|
| Name | `show_notification` |
| Description | `Show a notification message to the user on their screen` |

4. Add Parameter:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `message` | string | **Yes** | The message to display |

5. Click **Save**

---

### Tool 5: get_current_time

1. Click **Add Tool** → **Client**
2. Configure:

| Field | Value |
|-------|-------|
| Name | `get_current_time` |
| Description | `Get the current date and time from the user's browser` |

3. Parameters: None
4. Click **Save**

---

## Step 8: Upload Knowledge Base

1. In your agent settings, find **Knowledge Base** section
2. Click **Add** or **Upload**
3. Upload the `knowledge_base.txt` file
4. Wait for it to process
5. Click **Save**

The knowledge base contains:
- Clinic location and hours
- Doctor bios and specialties
- Appointment policies
- FAQs
- Emergency information

---

## Step 9: Get Your Agent ID

1. In your agent dashboard, look for the **Agent ID**
2. It's usually in the URL or settings panel
3. It looks like: `abc123def456...`
4. Copy this ID

---

## Step 10: Update Frontend with Agent ID

1. Open `templates/index.html`
2. Find line 55:
   ```javascript
   const AGENT_ID = 'YOUR_AGENT_ID_HERE';
   ```
3. Replace `YOUR_AGENT_ID_HERE` with your actual Agent ID:
   ```javascript
   const AGENT_ID = 'abc123def456...';
   ```
4. Save the file
5. Restart the server (Ctrl+C then `python main.py`)

---

## Step 11: Test the Agent

### Test Voice Assistant:

1. Open http://localhost:8000
2. Click **Start Voice Call**
3. Allow microphone access
4. Say: "I'd like to book an appointment with a cardiologist"
5. Follow the conversation flow

### Test Booking Form:

1. Open http://localhost:8000/form
2. Select doctor type
3. Choose a date
4. Select an available time slot
5. Enter name and email
6. Click Book Appointment

### Verify Booking in Excel:

1. Open `appointments.xlsx`
2. Check the booked slot - it should show:
   - `patient_name`: The name entered
   - `patient_email`: The email entered
   - `status`: "booked"

---

## API Endpoints Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Voice assistant page |
| `/form` | GET | Booking form page |
| `/health` | GET | Health check |
| `/doctors` | GET | List all doctors |
| `/availability` | POST | Check available slots |
| `/book` | POST | Book appointment |
| `/appointments` | GET | List all bookings |
| `/docs` | GET | Swagger API docs |

---

## Troubleshooting

### "Excel file is open in another program"

**Solution:** Close Excel completely, then try again.

---

### Tools not being called

**Check:**
1. Is ngrok running?
2. Did you update the URLs in ElevenLabs with your ngrok URL?
3. Is the server running (`python main.py`)?

**Test manually:**
```bash
curl https://YOUR_NGROK_URL/doctors
```

---

### "Connection refused" or "Failed to connect"

**Solutions:**
1. Make sure server is running: `python main.py`
2. Make sure ngrok is running: `ngrok http 8000`
3. Check if ngrok URL is correct in tool configurations

---

### Agent not responding correctly

**Check:**
1. Is system prompt configured correctly?
2. Are all tool descriptions clear?
3. Try the ElevenLabs playground to test directly

---

### Client tools not working

**Check:**
1. Did you add them as "Client" type (not Webhook)?
2. Is the Agent ID correct in index.html?
3. Check browser console for JavaScript errors (F12)

---

### Microphone not working

**Solutions:**
1. Allow microphone permission when prompted
2. Check browser settings for microphone access
3. Try a different browser (Chrome recommended)

---

## Quick Start Summary

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start server
python main.py

# 3. In another terminal, start ngrok
ngrok http 8000

# 4. Configure ElevenLabs agent with:
#    - System prompt from system_prompt.txt
#    - 3 webhook tools (use ngrok URL)
#    - 2 client tools
#    - Knowledge base from knowledge_base.txt

# 5. Update Agent ID in templates/index.html

# 6. Open http://localhost:8000 and start talking!
```

---

## Support

For issues with:
- **This project:** Check the troubleshooting section above
- **ElevenLabs:** Visit https://docs.elevenlabs.io
- **ngrok:** Visit https://ngrok.com/docs

---

Happy building! 🎉
