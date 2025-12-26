"""
ElevenLabs Voice Agent - Appointment Booking Backend
=====================================================
This FastAPI server provides webhook endpoints for ElevenLabs Conversational AI
to book doctor appointments by reading/writing to an Excel file.

Features you'll learn:
- Tool Calling: ElevenLabs will call these endpoints as "tools"
- Webhook Integration: How to structure responses for voice agents
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, EmailStr
import pandas as pd
from datetime import datetime
import os
import shutil
import tempfile

# Initialize FastAPI app
app = FastAPI(
    title="Doctor Appointment Booking API",
    description="Backend for ElevenLabs Voice Agent",
    version="1.0.0"
)

# Add CORS middleware (required for ElevenLabs to call your API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Path to your Excel file
BASE_DIR = os.path.dirname(__file__)
EXCEL_FILE = os.path.join(BASE_DIR, "appointments.xlsx")
SHEET_NAME = "Appointments"

# Mount static files
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")


# ============================================================================
# PYDANTIC MODELS (Request/Response schemas)
# ============================================================================

class AvailabilityRequest(BaseModel):
    """Request model for checking availability"""
    doctor_name: str | None = None
    doctor_type: str | None = None
    date: str  # Format: YYYY-MM-DD


class BookingRequest(BaseModel):
    """Request model for booking an appointment"""
    doctor_name: str
    date: str  # Format: YYYY-MM-DD
    start_time: str  # Format: HH:MM
    patient_name: str
    patient_email: str


class BookingResponse(BaseModel):
    """Response model for successful booking"""
    success: bool
    message: str
    appointment_id: int | None = None
    doctor_name: str | None = None
    date: str | None = None
    time: str | None = None


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def read_appointments() -> pd.DataFrame:
    """Read the appointments Excel file"""
    try:
        df = pd.read_excel(EXCEL_FILE, sheet_name=SHEET_NAME)
        # Convert date column to string for consistent comparison
        df['date'] = pd.to_datetime(df['date']).dt.strftime('%Y-%m-%d')
        # Convert patient columns to string type to avoid dtype issues
        df['patient_name'] = df['patient_name'].astype('object')
        df['patient_email'] = df['patient_email'].astype('object')
        return df
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading Excel file: {str(e)}")


def write_appointments(df: pd.DataFrame) -> None:
    """Write the appointments back to Excel file"""
    try:
        # Convert date back to datetime for Excel
        df['date'] = pd.to_datetime(df['date'])

        # Write to a temporary file first, then replace the original
        # This handles cases where Excel file might be open
        temp_dir = os.path.dirname(EXCEL_FILE)
        temp_fd, temp_path = tempfile.mkstemp(suffix='.xlsx', dir=temp_dir)
        os.close(temp_fd)

        try:
            df.to_excel(temp_path, sheet_name=SHEET_NAME, index=False)
            # Replace original file with temp file
            shutil.move(temp_path, EXCEL_FILE)
        except Exception:
            # Clean up temp file if it exists
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise
    except PermissionError:
        raise HTTPException(
            status_code=500,
            detail="Excel file is open in another program. Please close it and try again."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error writing to Excel file: {str(e)}")


# ============================================================================
# API ENDPOINTS (These become "Tools" in ElevenLabs)
# ============================================================================

@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve the home page with voice assistant"""
    with open(os.path.join(BASE_DIR, "templates", "index.html"), "r") as f:
        return f.read()


@app.get("/form", response_class=HTMLResponse)
async def form_page():
    """Serve the booking form page"""
    with open(os.path.join(BASE_DIR, "templates", "form.html"), "r") as f:
        return f.read()


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Appointment Booking API is running"}


@app.get("/doctors")
async def get_doctors():
    """
    TOOL 1: Get list of all doctors
    --------------------------------
    ElevenLabs will call this to tell users what doctors are available.

    Returns:
        List of doctors with their specializations
    """
    df = read_appointments()

    # Get unique doctors with their types
    doctors = df[['doctor_id', 'doctor_name', 'doctor_type']].drop_duplicates()
    doctors_list = doctors.to_dict('records')

    return {
        "success": True,
        "doctors": doctors_list,
        "message": f"We have {len(doctors_list)} doctors available: " +
                   ", ".join([f"{d['doctor_name']} ({d['doctor_type']})" for d in doctors_list])
    }


@app.post("/availability")
async def check_availability(request: AvailabilityRequest):
    """
    TOOL 2: Check doctor availability for a specific date
    ------------------------------------------------------
    ElevenLabs will call this when user asks about available slots.

    Args:
        doctor_name: Name of the doctor (e.g., "Dr Smith")
        doctor_type: Type of doctor (e.g., "Cardiologist") - alternative to doctor_name
        date: Date to check (format: YYYY-MM-DD)

    Returns:
        List of available time slots
    """
    df = read_appointments()

    # Filter by doctor (either by name or type)
    if request.doctor_name:
        df_filtered = df[df['doctor_name'].str.lower() == request.doctor_name.lower()]
    elif request.doctor_type:
        df_filtered = df[df['doctor_type'].str.lower() == request.doctor_type.lower()]
    else:
        raise HTTPException(status_code=400, detail="Please provide either doctor_name or doctor_type")

    if df_filtered.empty:
        return {
            "success": False,
            "available_slots": [],
            "message": f"No doctor found matching your criteria"
        }

    # Filter by date and availability
    df_filtered = df_filtered[
        (df_filtered['date'] == request.date) &
        (df_filtered['status'] == 'available')
    ]

    if df_filtered.empty:
        # Check if the doctor exists but has no slots on that date
        return {
            "success": True,
            "available_slots": [],
            "message": f"No available slots on {request.date}. Please try another date."
        }

    # Get the doctor name for the response
    doctor_name = df_filtered['doctor_name'].iloc[0]
    doctor_type = df_filtered['doctor_type'].iloc[0]

    # Get available slots
    slots = df_filtered[['appointment_id', 'start_time', 'end_time']].to_dict('records')

    # Format times for voice response
    time_list = [f"{s['start_time']} to {s['end_time']}" for s in slots]

    return {
        "success": True,
        "doctor_name": doctor_name,
        "doctor_type": doctor_type,
        "date": request.date,
        "available_slots": slots,
        "message": f"{doctor_name} ({doctor_type}) has {len(slots)} available slots on {request.date}: " +
                   ", ".join(time_list[:5]) + ("..." if len(time_list) > 5 else "")
    }


@app.post("/book")
async def book_appointment(request: BookingRequest):
    """
    TOOL 3: Book an appointment
    ----------------------------
    ElevenLabs will call this to finalize a booking.
    This writes the patient name and email to the Excel file!

    Args:
        doctor_name: Name of the doctor
        date: Appointment date (YYYY-MM-DD)
        start_time: Slot start time (HH:MM)
        patient_name: Patient's full name
        patient_email: Patient's email address

    Returns:
        Booking confirmation with appointment details
    """
    df = read_appointments()

    # Find the specific slot
    mask = (
        (df['doctor_name'].str.lower() == request.doctor_name.lower()) &
        (df['date'] == request.date) &
        (df['start_time'] == request.start_time) &
        (df['status'] == 'available')
    )

    matching_slots = df[mask]

    if matching_slots.empty:
        return BookingResponse(
            success=False,
            message=f"Sorry, the slot at {request.start_time} on {request.date} with {request.doctor_name} is no longer available. Please choose another time."
        )

    # Get the appointment ID
    idx = matching_slots.index[0]
    appointment_id = int(df.loc[idx, 'appointment_id'])

    # Update the Excel data
    df.loc[idx, 'patient_name'] = request.patient_name
    df.loc[idx, 'patient_email'] = request.patient_email
    df.loc[idx, 'status'] = 'booked'

    # Write back to Excel
    write_appointments(df)

    return BookingResponse(
        success=True,
        message=f"Appointment confirmed! {request.patient_name}, you are booked with {request.doctor_name} on {request.date} at {request.start_time}. A confirmation will be sent to {request.patient_email}.",
        appointment_id=appointment_id,
        doctor_name=request.doctor_name,
        date=request.date,
        time=request.start_time
    )


@app.get("/appointments")
async def get_all_appointments():
    """
    OPTIONAL: Get all appointments (for admin/debugging)
    """
    df = read_appointments()
    booked = df[df['status'] == 'booked']

    if booked.empty:
        return {
            "success": True,
            "bookings": [],
            "message": "No appointments booked yet"
        }

    bookings = booked[['appointment_id', 'doctor_name', 'doctor_type', 'date',
                       'start_time', 'end_time', 'patient_name', 'patient_email']].to_dict('records')

    return {
        "success": True,
        "bookings": bookings,
        "total": len(bookings)
    }


# ============================================================================
# RUN THE SERVER
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    print("Starting Appointment Booking API...")
    print("API Docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
