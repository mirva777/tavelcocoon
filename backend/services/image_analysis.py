from typing import Dict, Optional
import base64
import io
from PIL import Image
import numpy as np

class ImageAnalyzer:
    """
    Image analysis for skin comfort metrics
    Uses basic image processing to estimate skin conditions
    """

    async def analyze_skin(self, selfie_base64: Optional[str]) -> Dict[str, float]:
        """
        Analyze selfie for skin comfort metrics
        Returns: {dryness, redness, lip_dryness} (0-1 scale)
        """
        if not selfie_base64:
            # Return default values for no selfie
            return {
                "dryness": 0.5,
                "redness": 0.3,
                "lip_dryness": 0.5
            }

        try:
            # Decode base64 image
            # Handle data URL format (data:image/png;base64,...)
            if ',' in selfie_base64:
                selfie_base64 = selfie_base64.split(',')[1]

            image_data = base64.b64decode(selfie_base64)
            image = Image.open(io.BytesIO(image_data))

            # Convert to RGB if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')

            # Resize for faster processing
            image = image.resize((200, 200))
            img_array = np.array(image)

            # Analyze skin tone - focus on center region (face)
            h, w = img_array.shape[:2]
            center_region = img_array[h//4:3*h//4, w//4:3*w//4]

            # Calculate average RGB values
            avg_r = float(np.mean(center_region[:, :, 0]))
            avg_g = float(np.mean(center_region[:, :, 1]))
            avg_b = float(np.mean(center_region[:, :, 2]))

            # Simple heuristics for skin analysis:

            # Redness: higher R channel relative to G/B
            redness = min(1.0, max(0.0, (avg_r - avg_g) / 50.0))

            # Dryness: based on brightness and color variation
            # Dry skin tends to be lighter and less saturated
            brightness = (avg_r + avg_g + avg_b) / 3
            std_dev = float(np.std(center_region))
            dryness = min(1.0, max(0.0, (brightness - 100) / 100.0 - std_dev / 200.0))

            # Lip dryness: analyze lower center region
            lip_region = img_array[2*h//3:, w//3:2*w//3]
            lip_brightness = float(np.mean(lip_region))
            lip_dryness = min(1.0, max(0.0, (lip_brightness - 80) / 120.0))

            return {
                "dryness": round(dryness, 2),
                "redness": round(redness, 2),
                "lip_dryness": round(lip_dryness, 2)
            }

        except Exception as e:
            # If image analysis fails, return safe defaults
            print(f"Image analysis error: {e}")
            return {
                "dryness": 0.55,
                "redness": 0.35,
                "lip_dryness": 0.55
            }
