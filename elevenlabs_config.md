# ElevenLabs Conversational AI - Configuration Guide

## Overview
This guide shows you how to set up your appointment booking voice agent in ElevenLabs.

---

## Step 1: Create a Conversational AI Agent

1. Go to [ElevenLabs](https://elevenlabs.io/)
2. Navigate to **Conversational AI** in the sidebar
3. Click **Create Agent**
4. Choose a voice (recommended: "Rachel" or "Antoni" for professional tone)

---

## Step 2: Configure Custom Tools

In your ElevenLabs agent settings, add these **3 tools**:

### Tool 1: Get Doctors
```json
{
  "name": "get_doctors",
  "description": "Get the list of all available doctors and their specializations. Call this when the user wants to know what doctors or specialists are available.",
  "parameters": {
    "type": "object",
    "properties": {},
    "required": []
  },
  "webhook": {
    "url": "YOUR_SERVER_URL/doctors",
    "method": "GET"
  }
}
```

### Tool 2: Check Availability
```json
{
  "name": "check_availability",
  "description": "Check available appointment slots for a specific doctor on a specific date. Call this when the user wants to book an appointment or check availability.",
  "parameters": {
    "type": "object",
    "properties": {
      "doctor_name": {
        "type": "string",
        "description": "The name of the doctor (e.g., 'Dr Smith', 'Dr Patel', 'Dr Lee')"
      },
      "doctor_type": {
        "type": "string",
        "description": "The type/specialization of doctor (e.g., 'Cardiologist', 'Dermatologist', 'Neurologist')"
      },
      "date": {
        "type": "string",
        "description": "The date to check availability for, in YYYY-MM-DD format"
      }
    },
    "required": ["date"]
  },
  "webhook": {
    "url": "YOUR_SERVER_URL/availability",
    "method": "POST"
  }
}
```

### Tool 3: Book Appointment
```json
{
  "name": "book_appointment",
  "description": "Book an appointment for a patient. Call this ONLY after confirming the doctor, date, time, patient name, and patient email with the user.",
  "parameters": {
    "type": "object",
    "properties": {
      "doctor_name": {
        "type": "string",
        "description": "The name of the doctor"
      },
      "date": {
        "type": "string",
        "description": "The appointment date in YYYY-MM-DD format"
      },
      "start_time": {
        "type": "string",
        "description": "The appointment start time in HH:MM format (e.g., '09:00', '14:30')"
      },
      "patient_name": {
        "type": "string",
        "description": "The patient's full name"
      },
      "patient_email": {
        "type": "string",
        "description": "The patient's email address"
      }
    },
    "required": ["doctor_name", "date", "start_time", "patient_name", "patient_email"]
  },
  "webhook": {
    "url": "YOUR_SERVER_URL/book",
    "method": "POST"
  }
}
```

---

## Step 3: Expose Your Local Server

Since ElevenLabs needs to reach your server from the internet, you need to expose your local server.

### Option A: Using ngrok (Recommended for testing)
```bash
# Install ngrok from https://ngrok.com/
ngrok http 8000
```
This will give you a URL like: `https://abc123.ngrok.io`

### Option B: Using localtunnel
```bash
npx localtunnel --port 8000
```

### Option C: Deploy to cloud
- Deploy to Railway, Render, Heroku, or any cloud provider
- Use the deployed URL in tool configurations

---

## Step 4: Update Tool URLs

Replace `YOUR_SERVER_URL` in all tool configurations with your ngrok URL:
- `https://abc123.ngrok.io/doctors`
- `https://abc123.ngrok.io/availability`
- `https://abc123.ngrok.io/book`

---

## Testing Your Setup

1. Start your FastAPI server: `python main.py`
2. Start ngrok: `ngrok http 8000`
3. Update tool URLs in ElevenLabs with ngrok URL
4. Test in ElevenLabs agent playground
5. Try saying: "I'd like to book an appointment with a cardiologist"

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Excel file is open" error | Close the Excel file in any open program |
| Tool not called | Check webhook URL is correct and server is running |
| 404 errors | Verify ngrok is running and URL is updated |
| CORS errors | Already handled in the FastAPI server |
