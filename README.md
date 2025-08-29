# price_prediction_# Auction Price Prediction (FastAPI + Streamlit + Gemini)

This project provides a simple end-to-end prototype:
- **Backend**: FastAPI (Python) handles image upload and calls Google Gemini to estimate an auction price range.
- **Frontend**: Streamlit app for uploading an image and displaying the predicted price.

## Folder Structure
```
.
├── backend/
│   └── main.py          # FastAPI app with /predict and /health
├── frontend/
│   └── app.py           # Streamlit UI
├── requirements.txt
├── README.md
└── .env                 # (Create this) holds GEMINI_API_KEY and optional settings
```

## Prerequisites
- Python 3.10+
- A Google Gemini API key

## Setup
1. Clone/download this repo and open a terminal in the project root.
2. Create and activate a virtual environment (recommended):
   - Windows PowerShell:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Create a `.env` file in the project root:
   ```ini
   GEMINI_API_KEY=your_api_key_here
   # Optional: choose a model (default is gemini-1.5-flash)
   # GEMINI_MODEL=gemini-1.5-pro
   # Optional: backend URL for Streamlit (default http://localhost:8000)
   # BACKEND_URL=http://localhost:8000
   ```

## Run
### 1) Start FastAPI backend
```powershell
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
- Health check: http://localhost:8000/health
- Prediction endpoint: POST http://localhost:8000/predict (form-data key `file`)

### 2) Start Streamlit frontend
```powershell
streamlit run frontend/app.py
```
- Open the link printed by Streamlit (usually http://localhost:8501)

## Usage
1. In the Streamlit UI, upload an image (png/jpg/jpeg/webp).
2. Click **Submit**. The app posts the image to the FastAPI backend.
3. The backend calls Gemini with a prompt and the image to generate an estimated auction price range in USD.
4. The predicted range is displayed clearly in the UI.

## Notes
- Ensure your Gemini API key has access to the chosen model and that your billing/quotas allow image inputs.
- Supported image types: jpeg, jpg, png, webp.
- Errors (invalid file, API failures) are surfaced in the Streamlit UI.

## Troubleshooting
- If the backend logs `GEMINI_API_KEY not set`, ensure `.env` is created and contains your key, then restart the backend.
- If Streamlit can't reach the backend, verify the URL in the Settings panel or set `BACKEND_URL` in `.env`.
- For more accurate estimates, switch to a more capable model (e.g., `gemini-1.5-pro`) in `.env`.