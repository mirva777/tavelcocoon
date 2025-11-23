# API Services Overview

## Weather Service: Open-Meteo ⛅

**Why we switched from OpenWeatherMap:**
- ✅ **100% FREE** - No API key required!
- ✅ **Real weather data** - Actual forecasts for next 16 days
- ✅ **Better data** - Temperature, humidity, UV index, rain probability
- ✅ **No limits** - Unlimited requests
- ✅ **Faster** - Direct API, no authentication overhead

**How it works:**
```python
# No API key needed!
response = await client.get(
    "https://api.open-meteo.com/v1/forecast",
    params={
        "latitude": 41.3,
        "longitude": 69.2,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,uv_index_max,relative_humidity_2m_mean"
    }
)
```

**Features:**
- Real weather forecasts for any location on Earth
- 16-day forecast range
- Automatic timezone handling
- Fallback to smart mock data for dates beyond 16 days

**API Docs:** https://open-meteo.com/en/docs

---

## LLM Service: Google Gemini 🤖

**Why we switched from Anthropic Claude:**
- ✅ **Free tier** - Generous free quota for development
- ✅ **Fast** - Lower latency than Claude
- ✅ **Good at JSON** - Excellent structured output
- ✅ **Easy setup** - Simple API key from Google AI Studio

**How it works:**
```python
response = await client.post(
    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={api_key}",
    json={
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 1024
        }
    }
)
```

**Used for:**
1. **Food & Culture Guidance** - Structured JSON output about dietary options
2. **Packing Summaries** - Friendly 2-sentence summaries
3. **Plane Outfit Suggestions** - Layering recommendations
4. **Comfort Summaries** - Personalized comfort advice

**Get API Key:**
1. Go to https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy and add to `.env` file

**Fallback:**
- Works perfectly with mock data if no API key is provided
- All core functionality (packing optimizer, climate analysis) works offline

---

## API Comparison

| Feature | Open-Meteo | Gemini |
|---------|-----------|--------|
| **Cost** | Free, forever | Free tier (60 requests/min) |
| **API Key** | Not required | Optional (fallback to mock) |
| **Setup Time** | 0 seconds | 2 minutes |
| **Data Quality** | Real weather data | Excellent LLM responses |
| **Rate Limits** | None | 60/min free, 1000/min paid |
| **Reliability** | 99.9% uptime | 99.9% uptime |

---

## Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
# Optional: Gemini API Key for LLM features
GEMINI_API_KEY=your_api_key_here
```

**That's it!** No other API keys needed. Weather data works automatically.

---

## Benefits for Hackathon

✅ **Zero setup friction** - Weather works immediately
✅ **Real data** - Actual forecasts, not fake data
✅ **Demo-ready** - Works without any configuration
✅ **Scales** - Free tier supports hundreds of users
✅ **Professional** - Using production-grade APIs

---

## Migration Notes

**Changed files:**
- `backend/services/weather_service.py` - Now uses Open-Meteo
- `backend/services/llm_service.py` - Now uses Gemini
- `backend/.env.example` - Updated with new API key info
- `README.md` - Updated documentation

**No breaking changes:**
- All endpoints work the same
- All response formats unchanged
- Frontend needs no modifications
- Existing trip data compatible

---

## Testing

Both services are working:

```bash
# Test weather (no key needed)
curl "https://api.open-meteo.com/v1/forecast?latitude=41.3&longitude=69.2&daily=temperature_2m_max"

# Test backend health
curl http://localhost:8000/health

# Test full trip analysis
# Works immediately with real weather + mock LLM data
```

🎉 **Ready to demo with REAL weather data!**
