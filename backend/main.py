import os
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables from .env
load_dotenv()

# Get GEMINI API key from .env
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("⚠️ GEMINI_API_KEY not found. Please set it in your .env file.")

# Configure Gemini API
genai.configure(api_key=API_KEY)

# Create FastAPI app
app = FastAPI()

# Allow frontend (Streamlit) to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can restrict to Streamlit URL later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "Auction Price Prediction API is running 🚀"}

@app.post("/predict/")
async def predict_price(file: UploadFile = File(...)):
    try:
        # Save the uploaded image
        file_location = f"temp_{file.filename}"
        with open(file_location, "wb") as f:
            f.write(await file.read())

        # Use Gemini Vision model
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(
            [
                {"mime_type": "image/jpeg", "data": open(file_location, "rb").read()},
                "Predict the auction price of this object in USD with reasoning."
            ]
        )

        # Extract prediction
        prediction = response.text if response else "No prediction available"

        return {"predicted_price": prediction}

    except Exception as e:
        return {"error": str(e)}
