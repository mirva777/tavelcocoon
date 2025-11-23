from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models.input import TripAnalysisRequest
from models.output import TripAnalysisResponse, TripOverview, PackingPlan, PlaneOutfit, ComfortAnalysis
from models.account import UserProfile, LoginRequest, SaveTripRequest, TripMemory
from engines.climate_engine import ClimateEngine
from engines.packing_optimizer import PackingOptimizer
from engines.comfort_analyzer import ComfortAnalyzer
from engines.food_culture_engine import FoodCultureEngine
from data.clothing_catalog import CLOTHING_CATALOG
from services.weather_service import WeatherService
from services.geocoding_service import GeocodingService
from services.image_analysis import ImageAnalyzer
from services.llm_service import LLMService
from services.account_service import AccountService

app = FastAPI(title="Body Comfort Travel Planner API")

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://localhost:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
weather_service = WeatherService()
geocoding_service = GeocodingService()
image_analyzer = ImageAnalyzer()
llm_service = LLMService()
account_service = AccountService()

# Initialize engines
climate_engine = ClimateEngine(weather_service, geocoding_service)
packing_optimizer = PackingOptimizer(CLOTHING_CATALOG)
comfort_analyzer = ComfortAnalyzer(image_analyzer)
food_engine = FoodCultureEngine(llm_service)

@app.get("/")
async def root():
    return {"message": "Body Comfort Travel Planner API", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/api/analyze-trip", response_model=TripAnalysisResponse)
async def analyze_trip(request: TripAnalysisRequest):
    """
    Main endpoint: takes trip input, returns full analysis
    """
    try:
        print("🌦️  Analyzing climate...")
        # 1. Climate analysis
        daily_climate, climate_shocks = await climate_engine.analyze(
            request.origin, request.segments
        )

        print("🎒 Optimizing packing...")
        # 2. Packing optimization
        must_pack, optional, rent_or_buy = packing_optimizer.optimize(
            daily_climate=daily_climate,
            activities=request.activities,
            luggage_limit_kg=request.luggage_limit_kg
        )

        print("🤖 Validating packing with AI...")
        # 2b. Validate packing items with Gemini
        must_pack, optional = await llm_service.validate_packing_items(
            must_pack=must_pack,
            optional=optional,
            daily_climate=daily_climate,
            activities=request.activities
        )

        print("💆 Analyzing comfort needs...")
        # 3. Comfort analysis
        comfort_risks, comfort_kit = await comfort_analyzer.analyze(
            daily_climate=daily_climate,
            selfie_base64=request.selfie_base64
        )

        print("🍽️  Generating food guidance...")
        # 4. Food & culture guidance
        food_guidance = await food_engine.generate_guidance(
            origin=request.origin,
            segments=request.segments,
            diet=request.diet
        )

        print("✍️  Generating summaries...")
        # 5. Generate narratives with LLM
        packing_summary = await llm_service.generate_packing_summary(
            must_pack, optional, rent_or_buy, daily_climate, request.activities
        )

        # Get first and last climate days for plane outfit
        departure_day = daily_climate[0]
        arrival_day = daily_climate[-1]
        plane_outfit = await llm_service.generate_plane_outfit(departure_day, arrival_day)

        comfort_summary = await llm_service.generate_comfort_summary(comfort_risks, comfort_kit)

        brainwaves = await llm_service.generate_brainwaves(
            origin_city=request.origin.city,
            segments=[
                {
                    "city": seg.city,
                    "arrival": seg.arrival_date.isoformat(),
                    "departure": seg.departure_date.isoformat()
                }
                for seg in request.segments
            ],
            activities=request.activities,
            daily_climate=daily_climate,
            packing_summary=packing_summary,
            comfort_summary=comfort_summary
        )

        print("✅ Analysis complete!")
        # 6. Build response
        response = TripAnalysisResponse(
            trip_overview=TripOverview(
                segments=[
                    {
                        "city": seg.city,
                        "arrival": seg.arrival_date.isoformat(),
                        "departure": seg.departure_date.isoformat(),
                        "climate_summary": f"{daily_climate[i].climate_bucket.value if i < len(daily_climate) else 'mild'}"
                    }
                    for i, seg in enumerate(request.segments)
                ],
                climate_shocks=climate_shocks
            ),
            daily_climate=daily_climate,
            packing_plan=PackingPlan(
                must_pack=must_pack,
                optional=optional,
                rent_or_buy=rent_or_buy,
                total_weight_kg=round(sum(item.item.weight_kg for item in must_pack), 1),
                summary=packing_summary
            ),
            plane_outfit=PlaneOutfit(suggestions=plane_outfit),
            comfort_analysis=ComfortAnalysis(
                risks=comfort_risks,
                kit_items=comfort_kit,
                summary=comfort_summary
            ),
            food_guidance=food_guidance,
            ai_brainwaves=brainwaves
        )

        return response

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/account/login", response_model=UserProfile)
async def login_account(request: LoginRequest):
    try:
        return account_service.login(email=request.email, name=request.name)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.post("/api/account/save-trip", response_model=TripMemory)
async def save_trip_memory(request: SaveTripRequest):
    try:
        return account_service.save_trip(
            user_id=request.user_id,
            label=request.label,
            route_preview=request.route_preview,
            activities=request.activities,
            packing_note=request.packing_note,
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/api/account/dashboard/{user_id}", response_model=UserProfile)
async def account_dashboard(user_id: str):
    try:
        return account_service.dashboard(user_id)
    except Exception as exc:
        raise HTTPException(status_code=404, detail=str(exc))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
