# Quick Start Guide

## Terminal 1 - Backend

```bash
cd backend
source venv/bin/activate
python main.py
```

Backend will run on http://localhost:8000

## Terminal 2 - Frontend

```bash
cd frontend
npm run dev
```

Frontend will run on http://localhost:5173

## Testing the App

1. Open http://localhost:5173 in your browser
2. Fill in Step 1 (Trip Basics):
   - Origin: e.g., "Tashkent" or check "Use my current location"
   - Add destination(s) with dates
   - Set luggage limit
3. Fill in Step 2 (You & Plans):
   - Select activities
   - Choose dietary preferences
   - Optionally upload a selfie
4. Click "Analyze my trip" and view results!

## Example Trip for Demo

**Step 1:**
- Origin: Tashkent
- Destination 1: Istanbul (2025-12-01 to 2025-12-03)
- Destination 2: Zurich (2025-12-03 to 2025-12-06)
- Luggage: 20 kg

**Step 2:**
- Activities: City Exploration, Skiing
- Diet: Omnivore, Halal
- Food openness: Medium

This will generate a full analysis with packing recommendations, comfort tips, and food guidance!

## Troubleshooting

- **Backend not starting**: Make sure you activated the virtual environment and installed dependencies
- **Frontend errors**: Run `npm install` again
- **CORS errors**: Make sure backend is running on port 8000
- **API errors**: The app works with mock data by default, so you don't need API keys for demo

## API Keys (Optional)

Create `backend/.env` with:
```
OPENWEATHER_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
```

But the app works perfectly without them using smart mock data!
