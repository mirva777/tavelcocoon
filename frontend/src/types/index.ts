export interface Location {
  city: string;
  lat?: number;
  lon?: number;
}

export interface TripSegment {
  city: string;
  lat?: number;
  lon?: number;
  arrival_date: string;
  departure_date: string;
}

export interface DietPreferences {
  pattern: 'omnivore' | 'vegetarian' | 'vegan' | 'pescatarian';
  needs_halal: boolean;
  avoids_pork: boolean;
  avoids_beef: boolean;
  lactose_intolerant: boolean;
  gluten_sensitive: boolean;
  openness: 'low' | 'medium' | 'high';
}

export interface TripInput {
  origin: Location;
  segments: TripSegment[];
  luggage_limit_kg: number;
  activities: string[];
  diet: DietPreferences;
  selfie_base64?: string;
}

export interface ClothingItem {
  name: string;
  temp_min: number;
  temp_max: number;
  tags: string[];
  weight_kg: number;
  rental_possible: boolean;
  buyable_locally: boolean;
}

export interface PackingItem {
  item: ClothingItem;
  category: 'must_pack' | 'optional' | 'rent_or_buy';
  rationale: string;
}

export interface ComfortRisk {
  skin_dryness: number;
  lip_dryness: number;
  uv_risk: number;
  throat_dryness: number;
}

export interface ComfortKitItem {
  name: string;
  reason: string;
}

export interface FoodGuidance {
  city: string;
  halal_availability: string;
  veg_availability: string;
  safe_cuisines: string[];
  local_risks: string[];
  search_terms: string[];
  cultural_notes: string;
  comparison_to_origin: string;
}

export interface BrainwaveIdea {
  id: string;
  title: string;
  impact_area: 'packing' | 'comfort' | 'arrival' | 'food' | 'recovery' | string;
  hook: string;
  wow_factor: string;
  actions: string[];
  ai_leverage: string;
}

export interface TripMemory {
  trip_id: string;
  label: string;
  created_at: string;
  route_preview: string;
  activities: string[];
  packing_note?: string | null;
  reminder_flag?: string | null;
}

export interface Reminder {
  reminder_id: string;
  message: string;
  type: string;
  related_trip_id?: string | null;
  suggested_action?: string | null;
}

export interface UserProfile {
  user_id: string;
  email: string;
  name?: string | null;
  trips: TripMemory[];
  reminders: Reminder[];
}

export interface TripDay {
  date: string;
  city: string;
  temp_min: number;
  temp_max: number;
  humidity: number;
  rain_prob: number;
  uv_index: number;
  climate_bucket: string;
}

export interface ClimateShock {
  from_city: string;
  to_city: string;
  temp_delta: number;
  humidity_delta: number;
  severity: string;
}

export interface TripAnalysisResponse {
  trip_overview: {
    segments: Array<{
      city: string;
      arrival: string;
      departure: string;
      climate_summary: string;
    }>;
    climate_shocks: ClimateShock[];
  };
  daily_climate: TripDay[];
  packing_plan: {
    must_pack: PackingItem[];
    optional: PackingItem[];
    rent_or_buy: PackingItem[];
    total_weight_kg: number;
    summary: string;
  };
  plane_outfit: {
    suggestions: string[];
  };
  comfort_analysis: {
    risks: ComfortRisk;
    kit_items: ComfortKitItem[];
    summary: string;
  };
  food_guidance: FoodGuidance[];
  ai_brainwaves: BrainwaveIdea[];
}
