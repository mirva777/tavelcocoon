from models.internal import ClothingItem

CLOTHING_CATALOG = [
    # Core Essentials - Always needed
    ClothingItem(name="Underwear (5 pairs)", temp_min=-20, temp_max=40, tags=["underwear", "essential"], weight_kg=0.5, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Socks (5 pairs)", temp_min=-20, temp_max=40, tags=["underwear", "essential"], weight_kg=0.3, rental_possible=False, buyable_locally=True),
    
    # T-shirts & Tops - Temperature versatile
    ClothingItem(name="T-shirts (3)", temp_min=15, temp_max=40, tags=["city", "versatile", "beach", "casual"], weight_kg=0.6, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Long-sleeve shirts (2)", temp_min=5, temp_max=25, tags=["city", "versatile", "hiking"], weight_kg=0.5, rental_possible=False, buyable_locally=False),
    ClothingItem(name="Tank tops (2)", temp_min=20, temp_max=40, tags=["beach", "hot", "casual"], weight_kg=0.2, rental_possible=False, buyable_locally=True),
    
    # Base Layers - Cold weather
    ClothingItem(name="Thermal underwear set", temp_min=-20, temp_max=10, tags=["base_layer", "skiing", "hiking", "cold"], weight_kg=0.4, rental_possible=False, buyable_locally=False),
    ClothingItem(name="Fleece or wool sweater", temp_min=-10, temp_max=15, tags=["city", "versatile", "hiking"], weight_kg=0.6, rental_possible=False, buyable_locally=False),
    
    # Mid Layers
    ClothingItem(name="Light cardigan or hoodie", temp_min=10, temp_max=25, tags=["city", "versatile", "casual"], weight_kg=0.5, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Heavy fleece jacket", temp_min=-15, temp_max=10, tags=["hiking", "skiing", "city", "cold"], weight_kg=0.8, rental_possible=False, buyable_locally=False),
    
    # Outer Layers - Weather protection
    ClothingItem(name="Waterproof rain jacket", temp_min=0, temp_max=30, tags=["rainproof", "city", "hiking", "versatile"], weight_kg=0.5, rental_possible=False, buyable_locally=False),
    ClothingItem(name="Packable down jacket", temp_min=-25, temp_max=10, tags=["city", "skiing", "cold"], weight_kg=0.7, rental_possible=False, buyable_locally=False),
    ClothingItem(name="Heavy winter coat", temp_min=-30, temp_max=5, tags=["city", "skiing", "very_cold"], weight_kg=2.0, rental_possible=True, buyable_locally=False),
    
    # Pants & Bottoms - Core
    ClothingItem(name="Jeans or casual pants", temp_min=-5, temp_max=30, tags=["city", "versatile", "business"], weight_kg=0.8, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Shorts (2 pairs)", temp_min=18, temp_max=40, tags=["beach", "city", "hot", "casual"], weight_kg=0.4, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Leggings or yoga pants", temp_min=10, temp_max=35, tags=["city", "versatile", "comfort", "hiking"], weight_kg=0.3, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Technical hiking pants", temp_min=-10, temp_max=25, tags=["hiking", "outdoor", "versatile"], weight_kg=0.5, rental_possible=False, buyable_locally=False),
    
    # Specialized Snow/Ski Gear - Rental candidates
    ClothingItem(name="Ski/snowboard jacket", temp_min=-30, temp_max=5, tags=["skiing", "snow"], weight_kg=2.2, rental_possible=True, buyable_locally=False),
    ClothingItem(name="Ski/snowboard pants", temp_min=-30, temp_max=5, tags=["skiing", "snow"], weight_kg=1.8, rental_possible=True, buyable_locally=False),
    ClothingItem(name="Ski helmet", temp_min=-30, temp_max=5, tags=["skiing"], weight_kg=0.8, rental_possible=True, buyable_locally=False),
    ClothingItem(name="Ski goggles", temp_min=-30, temp_max=10, tags=["skiing"], weight_kg=0.3, rental_possible=True, buyable_locally=False),
    ClothingItem(name="Ski gloves", temp_min=-30, temp_max=5, tags=["skiing", "snow"], weight_kg=0.3, rental_possible=True, buyable_locally=True),
    
    # Beach & Swimming
    ClothingItem(name="Swimsuit", temp_min=20, temp_max=40, tags=["beach", "swimming"], weight_kg=0.2, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Beach cover-up", temp_min=20, temp_max=40, tags=["beach", "resort"], weight_kg=0.2, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Quick-dry towel", temp_min=15, temp_max=40, tags=["beach", "swimming", "hiking"], weight_kg=0.3, rental_possible=False, buyable_locally=True),
    
    # Religious/Cultural Attire
    ClothingItem(name="Headscarf or shawl", temp_min=-10, temp_max=40, tags=["religious_visits", "mosque", "cultural"], weight_kg=0.1, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Modest long pants or skirt", temp_min=10, temp_max=40, tags=["religious_visits", "mosque", "city", "cultural"], weight_kg=0.4, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Long-sleeve modest top", temp_min=10, temp_max=40, tags=["religious_visits", "mosque", "cultural"], weight_kg=0.3, rental_possible=False, buyable_locally=True),
    
    # Business/Formal
    ClothingItem(name="Dress shirt or blouse", temp_min=10, temp_max=35, tags=["business", "dress", "formal"], weight_kg=0.3, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Dress pants or skirt", temp_min=10, temp_max=35, tags=["business", "dress", "formal"], weight_kg=0.5, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Blazer or jacket", temp_min=5, temp_max=30, tags=["business", "dress", "formal"], weight_kg=0.7, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Dress shoes", temp_min=-5, temp_max=35, tags=["business", "dress", "formal"], weight_kg=1.0, rental_possible=False, buyable_locally=True),
    
    # Nightlife/Going Out
    ClothingItem(name="Nice dress or outfit", temp_min=10, temp_max=35, tags=["nightlife", "dress", "going_out"], weight_kg=0.4, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Stylish shoes", temp_min=5, temp_max=35, tags=["nightlife", "city", "going_out"], weight_kg=0.7, rental_possible=False, buyable_locally=True),
    
    # Footwear - Essential
    ClothingItem(name="Comfortable walking shoes", temp_min=-10, temp_max=35, tags=["city", "versatile", "walking"], weight_kg=0.9, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Hiking boots or trail shoes", temp_min=-15, temp_max=30, tags=["hiking", "outdoor"], weight_kg=1.3, rental_possible=False, buyable_locally=False),
    ClothingItem(name="Sandals or flip-flops", temp_min=15, temp_max=40, tags=["beach", "casual", "resort"], weight_kg=0.3, rental_possible=False, buyable_locally=True),
    
    # Accessories - Practical
    ClothingItem(name="Sun hat or cap", temp_min=15, temp_max=40, tags=["beach", "hiking", "sun_protection"], weight_kg=0.2, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Winter hat/beanie", temp_min=-30, temp_max=10, tags=["cold", "skiing", "winter"], weight_kg=0.1, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Warm gloves", temp_min=-30, temp_max=5, tags=["cold", "winter", "city"], weight_kg=0.2, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Sunglasses", temp_min=10, temp_max=40, tags=["beach", "city", "sun_protection", "versatile"], weight_kg=0.1, rental_possible=False, buyable_locally=True),
    ClothingItem(name="Scarf", temp_min=-20, temp_max=20, tags=["city", "versatile", "cold"], weight_kg=0.2, rental_possible=False, buyable_locally=True),
]
