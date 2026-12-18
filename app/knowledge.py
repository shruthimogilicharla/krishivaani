"""Agronomy knowledge used by the farmer (no-lab-test) mode.

Everything here is a plain, editable table so agronomists can tune it without
touching the model. Climate ranges are approximate season normals per
agro-climatic zone; soil ranges are typical nutrient levels per soil type,
scaled to the units used in the training dataset.
"""
from __future__ import annotations

SEASONS = ("kharif", "rabi", "zaid")
SOILS = ("alluvial", "black", "red", "laterite", "sandy", "mountain", "unknown")

# state -> agro-climatic zone
STATE_ZONE = {
    "andhra_pradesh": "central_deccan", "arunachal_pradesh": "northeast", "assam": "northeast",
    "bihar": "east_humid", "chhattisgarh": "central_deccan", "goa": "south_coastal",
    "gujarat": "central_deccan", "haryana": "nw_plains", "himachal_pradesh": "himalayan",
    "jammu_kashmir": "himalayan", "jharkhand": "east_humid", "karnataka": "south_coastal",
    "kerala": "south_coastal", "madhya_pradesh": "central_deccan", "maharashtra": "central_deccan",
    "manipur": "northeast", "meghalaya": "northeast", "mizoram": "northeast", "nagaland": "northeast",
    "odisha": "east_humid", "punjab": "nw_plains", "rajasthan": "arid", "sikkim": "himalayan",
    "tamil_nadu": "south_coastal", "telangana": "central_deccan", "tripura": "northeast",
    "uttar_pradesh": "nw_plains", "uttarakhand": "himalayan", "west_bengal": "east_humid",
    "delhi": "nw_plains",
}

# zone -> season -> (low, high) for temperature degC, humidity %, rainfall index (mm)
CLIMATE = {
    "nw_plains": {
        "kharif": {"temperature": (26, 34), "humidity": (60, 85), "rainfall": (80, 200)},
        "rabi": {"temperature": (12, 24), "humidity": (15, 65), "rainfall": (30, 90)},
        "zaid": {"temperature": (28, 38), "humidity": (20, 55), "rainfall": (20, 60)},
    },
    "east_humid": {
        "kharif": {"temperature": (25, 32), "humidity": (75, 95), "rainfall": (150, 300)},
        "rabi": {"temperature": (16, 26), "humidity": (40, 75), "rainfall": (30, 110)},
        "zaid": {"temperature": (27, 35), "humidity": (60, 90), "rainfall": (40, 120)},
    },
    "arid": {
        "kharif": {"temperature": (27, 36), "humidity": (40, 75), "rainfall": (30, 100)},
        "rabi": {"temperature": (14, 26), "humidity": (14, 45), "rainfall": (20, 80)},
        "zaid": {"temperature": (30, 40), "humidity": (15, 45), "rainfall": (20, 40)},
    },
    "central_deccan": {
        "kharif": {"temperature": (24, 31), "humidity": (65, 90), "rainfall": (80, 220)},
        "rabi": {"temperature": (17, 27), "humidity": (15, 60), "rainfall": (30, 100)},
        "zaid": {"temperature": (29, 38), "humidity": (20, 55), "rainfall": (20, 60)},
    },
    "south_coastal": {
        "kharif": {"temperature": (24, 30), "humidity": (80, 98), "rainfall": (150, 300)},
        "rabi": {"temperature": (23, 29), "humidity": (65, 92), "rainfall": (80, 200)},
        "zaid": {"temperature": (27, 33), "humidity": (70, 92), "rainfall": (50, 150)},
    },
    "himalayan": {
        "kharif": {"temperature": (16, 26), "humidity": (70, 95), "rainfall": (100, 250)},
        "rabi": {"temperature": (5, 16), "humidity": (40, 75), "rainfall": (50, 130)},
        "zaid": {"temperature": (14, 24), "humidity": (50, 85), "rainfall": (60, 130)},
    },
    "northeast": {
        "kharif": {"temperature": (22, 30), "humidity": (80, 98), "rainfall": (180, 300)},
        "rabi": {"temperature": (12, 22), "humidity": (60, 85), "rainfall": (40, 120)},
        "zaid": {"temperature": (20, 28), "humidity": (75, 95), "rainfall": (100, 250)},
    },
}

# soil type -> (low, high) for N, P, K, ph
SOIL = {
    "alluvial": {"N": (15, 120), "P": (30, 75), "K": (20, 60), "ph": (6.2, 7.6)},
    "black": {"N": (40, 140), "P": (25, 70), "K": (15, 90), "ph": (6.8, 8.2)},
    "red": {"N": (10, 60), "P": (15, 70), "K": (10, 50), "ph": (5.5, 7.0)},
    "laterite": {"N": (10, 110), "P": (10, 40), "K": (15, 45), "ph": (5.0, 6.5)},
    "sandy": {"N": (5, 50), "P": (20, 70), "K": (10, 40), "ph": (6.8, 8.2)},
    "mountain": {"N": (10, 60), "P": (15, 145), "K": (15, 205), "ph": (5.5, 6.8)},
    "unknown": {"N": (0, 140), "P": (5, 145), "K": (5, 205), "ph": (5.5, 7.5)},
}

# How well each crop fits each sowing season (1 = main season).
_PERENNIAL = {"kharif": 0.6, "rabi": 0.35, "zaid": 0.25}
SEASON_FIT = {
    "rice": {"kharif": 1.0, "rabi": 0.4, "zaid": 0.3},
    "maize": {"kharif": 1.0, "rabi": 0.7, "zaid": 0.6},
    "chickpea": {"kharif": 0.05, "rabi": 1.0, "zaid": 0.05},
    "kidneybeans": {"kharif": 0.5, "rabi": 0.8, "zaid": 0.2},
    "pigeonpeas": {"kharif": 1.0, "rabi": 0.2, "zaid": 0.1},
    "mothbeans": {"kharif": 1.0, "rabi": 0.05, "zaid": 0.5},
    "mungbean": {"kharif": 0.9, "rabi": 0.3, "zaid": 1.0},
    "blackgram": {"kharif": 1.0, "rabi": 0.5, "zaid": 0.6},
    "lentil": {"kharif": 0.05, "rabi": 1.0, "zaid": 0.05},
    "watermelon": {"kharif": 0.15, "rabi": 0.3, "zaid": 1.0},
    "muskmelon": {"kharif": 0.15, "rabi": 0.3, "zaid": 1.0},
    "cotton": {"kharif": 1.0, "rabi": 0.05, "zaid": 0.05},
    "jute": {"kharif": 0.8, "rabi": 0.05, "zaid": 0.9},
    **{c: dict(_PERENNIAL) for c in (
        "pomegranate", "banana", "mango", "grapes", "apple", "orange", "papaya", "coconut", "coffee")},
}

# How common each crop is in each zone (1 = widely grown).
ZONE_FIT = {
    "apple": {"himalayan": 1.0},
    "coffee": {"south_coastal": 0.9, "northeast": 0.2},
    "coconut": {"south_coastal": 0.8, "east_humid": 0.5, "northeast": 0.3, "central_deccan": 0.3},
    "jute": {"east_humid": 1.0, "northeast": 0.7},
    "cotton": {"central_deccan": 1.0, "nw_plains": 0.8, "arid": 0.8, "south_coastal": 0.3},
    "rice": {"east_humid": 1.0, "south_coastal": 1.0, "northeast": 1.0, "nw_plains": 0.9,
             "central_deccan": 0.8, "himalayan": 0.5, "arid": 0.2},
    "maize": {"central_deccan": 0.9, "himalayan": 0.8, "nw_plains": 0.7, "east_humid": 0.7,
              "south_coastal": 0.6, "arid": 0.6, "northeast": 0.7},
    "chickpea": {"central_deccan": 1.0, "nw_plains": 0.8, "arid": 0.8, "east_humid": 0.5,
                 "south_coastal": 0.4, "himalayan": 0.3, "northeast": 0.2},
    "kidneybeans": {"himalayan": 1.0, "nw_plains": 0.4, "central_deccan": 0.4, "east_humid": 0.3,
                    "south_coastal": 0.3, "arid": 0.2, "northeast": 0.4},
    "pigeonpeas": {"central_deccan": 1.0, "east_humid": 0.6, "south_coastal": 0.6, "nw_plains": 0.5,
                   "arid": 0.5, "northeast": 0.3, "himalayan": 0.2},
    "mothbeans": {"arid": 1.0, "nw_plains": 0.5, "central_deccan": 0.4},
    "mungbean": {"arid": 0.8, "nw_plains": 0.7, "central_deccan": 0.7, "east_humid": 0.6,
                 "south_coastal": 0.6, "northeast": 0.4, "himalayan": 0.4},
    "blackgram": {"central_deccan": 0.9, "south_coastal": 0.8, "east_humid": 0.7, "nw_plains": 0.5,
                  "arid": 0.4, "northeast": 0.5, "himalayan": 0.3},
    "lentil": {"east_humid": 1.0, "nw_plains": 0.8, "central_deccan": 0.8, "northeast": 0.4,
               "himalayan": 0.4, "arid": 0.3, "south_coastal": 0.1},
    "pomegranate": {"central_deccan": 1.0, "arid": 0.7, "south_coastal": 0.3, "nw_plains": 0.2},
    "banana": {"south_coastal": 0.9, "central_deccan": 0.6, "east_humid": 0.7, "northeast": 0.7,
               "nw_plains": 0.3, "arid": 0.3},
    "mango": {"central_deccan": 0.9, "east_humid": 0.9, "south_coastal": 0.9, "nw_plains": 0.7,
              "arid": 0.3, "northeast": 0.4, "himalayan": 0.2},
    "grapes": {"central_deccan": 1.0, "south_coastal": 0.2, "nw_plains": 0.1, "arid": 0.1},
    "watermelon": {"nw_plains": 0.7, "east_humid": 0.7, "central_deccan": 0.7, "south_coastal": 0.7,
                   "arid": 0.6, "northeast": 0.4, "himalayan": 0.2},
    "muskmelon": {"nw_plains": 0.8, "central_deccan": 0.6, "east_humid": 0.5, "arid": 0.6,
                  "south_coastal": 0.5, "northeast": 0.3, "himalayan": 0.2},
    "orange": {"central_deccan": 0.9, "northeast": 0.9, "himalayan": 0.5, "nw_plains": 0.4,
               "south_coastal": 0.3, "east_humid": 0.3, "arid": 0.2},
    "papaya": {"south_coastal": 0.45, "east_humid": 0.4, "central_deccan": 0.35, "nw_plains": 0.3,
               "northeast": 0.3, "arid": 0.2, "himalayan": 0.1},
}
ZONE_FLOOR = 0.03  # a crop not listed for a zone is rare there, not impossible

# Minimum Support Price, Rs per quintal (Government of India, PIB):
# Kharif crops: KMS 2026-27 (approved 13 May 2026). Gram & lentil: RMS 2027-28
# (approved 30 Sep 2026). Coconut: milling copra, 2026 season.
MSP = {
    "rice": 2441, "maize": 2410, "pigeonpeas": 8450, "mungbean": 8780, "blackgram": 8200,
    "cotton": 8267, "chickpea": 5958, "lentil": 7390, "coconut": 12027,
}
MSP_NOTE = ("MSP in Rs/quintal from Government of India announcements: kharif crops KMS 2026-27, "
            "gram and lentil RMS 2027-28, coconut = milling copra 2026.")

# Crop facts. water: low / medium / high. days: typical sowing-to-first-harvest.
CROPS = {
    "rice": {"emoji": "🌾", "water": "high", "days": "110-150",
             "names": {"en": "Rice (Paddy)", "hi": "धान", "te": "వరి", "bn": "ধান"},
             "tip": "Keep 2-5 cm standing water after transplanting; split nitrogen in 3 doses."},
    "maize": {"emoji": "🌽", "water": "medium", "days": "90-110",
              "names": {"en": "Maize", "hi": "मक्का", "te": "మొక్కజొన్న", "bn": "ভুট্টা"},
              "tip": "Needs good drainage; do not let water stand near the roots."},
    "chickpea": {"emoji": "🫘", "water": "low", "days": "95-110",
                 "names": {"en": "Chickpea (Gram)", "hi": "चना", "te": "శనగలు", "bn": "ছোলা"},
                 "tip": "One irrigation at flowering is enough; avoid excess water."},
    "kidneybeans": {"emoji": "🫘", "water": "medium", "days": "100-120",
                    "names": {"en": "Kidney beans (Rajma)", "hi": "राजमा", "te": "రాజ్మా", "bn": "রাজমা"},
                    "tip": "Sensitive to frost and waterlogging; sow on raised beds."},
    "pigeonpeas": {"emoji": "🫛", "water": "low", "days": "150-180",
                   "names": {"en": "Pigeon pea (Tur/Arhar)", "hi": "अरहर", "te": "కందులు", "bn": "অড়হর"},
                   "tip": "Good for intercropping with cotton, maize or soybean."},
    "mothbeans": {"emoji": "🫛", "water": "low", "days": "70-90",
                  "names": {"en": "Moth bean", "hi": "मोठ", "te": "మోత్ బీన్స్", "bn": "মথ কলাই"},
                  "tip": "Very drought tolerant; suits sandy, low-rain fields."},
    "mungbean": {"emoji": "🫛", "water": "low", "days": "60-75",
                 "names": {"en": "Green gram (Moong)", "hi": "मूंग", "te": "పెసలు", "bn": "মুগ"},
                 "tip": "Short crop; fits between two main crops and improves soil nitrogen."},
    "blackgram": {"emoji": "🫘", "water": "low", "days": "70-90",
                  "names": {"en": "Black gram (Urad)", "hi": "उड़द", "te": "మినుములు", "bn": "মাষকলাই"},
                  "tip": "Grows well on rice-fallow land with residual moisture."},
    "lentil": {"emoji": "🫘", "water": "low", "days": "110-130",
               "names": {"en": "Lentil (Masur)", "hi": "मसूर", "te": "మసూర్ పప్పు", "bn": "মসুর"},
               "tip": "Sow in cool weather; one or two light irrigations are enough."},
    "pomegranate": {"emoji": "🍎", "water": "low", "days": "2-3 years (fruit)",
                    "names": {"en": "Pomegranate", "hi": "अनार", "te": "దానిమ్మ", "bn": "ডালিম"},
                    "tip": "Drip irrigation saves water and reduces fruit cracking."},
    "banana": {"emoji": "🍌", "water": "high", "days": "300-365",
               "names": {"en": "Banana", "hi": "केला", "te": "అరటి", "bn": "কলা"},
               "tip": "Heavy feeder; give potash regularly and protect from strong wind."},
    "mango": {"emoji": "🥭", "water": "medium", "days": "3-5 years (fruit)",
              "names": {"en": "Mango", "hi": "आम", "te": "మామిడి", "bn": "আম"},
              "tip": "Plant grafted saplings at the start of the monsoon."},
    "grapes": {"emoji": "🍇", "water": "medium", "days": "2 years (fruit)",
               "names": {"en": "Grapes", "hi": "अंगूर", "te": "ద్రాక్ష", "bn": "আঙুর"},
               "tip": "Needs trellis support and dry weather at ripening."},
    "watermelon": {"emoji": "🍉", "water": "medium", "days": "80-100",
                   "names": {"en": "Watermelon", "hi": "तरबूज", "te": "పుచ్చకాయ", "bn": "তরমুজ"},
                   "tip": "Summer crop; sandy loam and mulching give sweeter fruit."},
    "muskmelon": {"emoji": "🍈", "water": "medium", "days": "80-95",
                  "names": {"en": "Muskmelon", "hi": "खरबूजा", "te": "ఖర్బూజ", "bn": "খরমুজ"},
                  "tip": "Reduce watering near harvest for better sweetness."},
    "apple": {"emoji": "🍏", "water": "medium", "days": "4-5 years (fruit)",
              "names": {"en": "Apple", "hi": "सेब", "te": "ఆపిల్", "bn": "আপেল"},
              "tip": "Needs winter chilling; suits hill areas above about 1500 m."},
    "orange": {"emoji": "🍊", "water": "medium", "days": "3-4 years (fruit)",
               "names": {"en": "Orange", "hi": "संतरा", "te": "నారింజ", "bn": "কমলা"},
               "tip": "Avoid waterlogging; well-drained slopes are ideal."},
    "papaya": {"emoji": "🍈", "water": "medium", "days": "270-300",
               "names": {"en": "Papaya", "hi": "पपीता", "te": "బొప్పాయి", "bn": "পেঁপে"},
               "tip": "Fast income crop; water must drain quickly after rain."},
    "coconut": {"emoji": "🥥", "water": "high", "days": "5-6 years (nuts)",
                "names": {"en": "Coconut", "hi": "नारियल", "te": "కొబ్బరి", "bn": "নারকেল"},
                "tip": "Best in humid coastal areas; basin irrigation in dry months."},
    "cotton": {"emoji": "☁️", "water": "medium", "days": "150-180",
               "names": {"en": "Cotton", "hi": "कपास", "te": "పత్తి", "bn": "তুলা"},
               "tip": "Black soil holds moisture well for cotton; watch for pink bollworm."},
    "jute": {"emoji": "🌿", "water": "high", "days": "120-150",
             "names": {"en": "Jute", "hi": "जूट", "te": "జనుము", "bn": "পাট"},
             "tip": "Needs warm, humid weather and clean water for retting."},
    "coffee": {"emoji": "☕", "water": "medium", "days": "3-4 years (beans)",
               "names": {"en": "Coffee", "hi": "कॉफ़ी", "te": "కాఫీ", "bn": "কফি"},
               "tip": "Grows under shade trees on hill slopes with good rain."},
}
