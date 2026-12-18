"""Crop plan knowledge: seed varieties, life-cycle stages, pests/diseases and harvest.

Stage timings are fractions of the chosen variety's duration, so a 120-day and a
145-day rice get different calendars. Pest windows are tied to stages.

Plant protection follows Integrated Pest Management (IPM): natural / cultural
methods first, then a chemical option only if the pest crosses the threshold.
Only active ingredients that are registered (not banned) in India are named.
Always use the dose on the product label and confirm with the local KVK or the
Kisan Call Centre (1800-180-1551).
"""
from __future__ import annotations

from datetime import date, timedelta

KCC = "1800-180-1551"

SAFETY = [
    "Read the label. Use only the dose written on the pack; never mix chemicals on your own.",
    "Wear gloves, mask, full sleeves and boots while spraying. Do not eat, drink or smoke.",
    "Spray in the early morning or evening, not in wind or before rain. Keep children and animals away.",
    "Respect the waiting period on the label before harvest. Wash hands and clothes after spraying.",
    "Store pesticides locked, away from food. Never reuse empty containers.",
]

# ------------------------------------------------------------------ annual crops
# stages: (key, start_fraction, end_fraction, what to do)
# pests: name, kind, stage keys, signs, ipm (natural first), chemical (only if needed)
C = {}

C["rice"] = {
    "stages": [
        ("nursery", 0.00, 0.17, "Treat seed with Trichoderma or Pseudomonas; raise seedlings in a nursery bed."),
        ("transplanting", 0.17, 0.22, "Transplant 2-3 seedlings per hill at about 20 x 15 cm."),
        ("tillering", 0.22, 0.45, "Keep 2-5 cm water. Give the first nitrogen top-dressing."),
        ("panicle_initiation", 0.45, 0.60, "Second nitrogen dose. Do not let the field dry out."),
        ("flowering", 0.60, 0.72, "Keep water standing. Avoid spraying during morning flowering hours."),
        ("grain_filling", 0.72, 0.93, "Drain the field 10-15 days before harvest."),
        ("harvest", 0.93, 1.00, "Harvest when 80-85% of grains turn golden."),
    ],
    "harvest_signs": "80-85% of grains golden yellow; grains hard when pressed.",
    "varieties": [
        {"name": "Swarna (MTU 7029)", "days": 145, "tags": ["rainfed", "irrigated", "high_yield"], "seasons": ["kharif"],
         "zones": ["east_humid", "central_deccan", "south_coastal", "northeast"]},
        {"name": "Swarna-Sub1", "days": 145, "tags": ["rainfed", "flood_tolerant"], "seasons": ["kharif"],
         "zones": ["east_humid", "northeast"]},
        {"name": "Sahbhagi Dhan", "days": 105, "tags": ["rainfed", "drought_tolerant", "short_duration"],
         "seasons": ["kharif"], "zones": ["east_humid", "central_deccan", "nw_plains"]},
        {"name": "MTU 1010", "days": 120, "tags": ["irrigated", "short_duration"], "seasons": ["kharif", "rabi", "zaid"],
         "zones": ["central_deccan", "south_coastal", "east_humid"]},
        {"name": "Pusa Basmati 1121", "days": 140, "tags": ["irrigated", "premium_price"], "seasons": ["kharif"],
         "zones": ["nw_plains"]},
        {"name": "IR 64", "days": 120, "tags": ["irrigated", "short_duration"], "seasons": ["kharif", "rabi", "zaid"],
         "zones": []},
    ],
    "pests": [
        {"name": "Stem borer", "kind": "insect", "stages": ["tillering", "panicle_initiation"],
         "signs": "Central shoot dries ('dead heart'); later, white empty ears.",
         "ipm": "Clip seedling tips before transplanting to remove egg masses; pheromone traps; Trichogramma cards.",
         "chemical": "Chlorantraniliprole 0.4% GR or cartap hydrochloride 4G, only if dead hearts exceed about 5%."},
        {"name": "Brown planthopper", "kind": "insect", "stages": ["panicle_initiation", "flowering", "grain_filling"],
         "signs": "Round dry patches ('hopperburn'); brown insects at the base of plants.",
         "ipm": "Avoid excess nitrogen; leave a 30 cm alley every 2 m; drain water for 3-4 days.",
         "chemical": "Pymetrozine 50 WG at the base of plants. Do not use synthetic pyrethroids (they make it worse)."},
        {"name": "Blast", "kind": "disease", "stages": ["tillering", "panicle_initiation", "flowering"],
         "signs": "Eye-shaped grey spots with brown edges on leaves; neck of the ear turns black.",
         "ipm": "Resistant variety, balanced nitrogen, seed treatment with Pseudomonas.",
         "chemical": "Tricyclazole 75 WP at first symptoms."},
        {"name": "Sheath blight", "kind": "disease", "stages": ["panicle_initiation", "flowering"],
         "signs": "Oval grey-green spots on the sheath near the water line.",
         "ipm": "Wider spacing, remove weeds, avoid excess nitrogen.",
         "chemical": "Hexaconazole 5 EC or validamycin 3 L sprayed at the base."},
    ],
}

C["maize"] = {
    "stages": [
        ("sowing", 0.00, 0.08, "Sow on ridges for drainage; treat seed with an approved fungicide."),
        ("vegetative", 0.08, 0.45, "Weed at 3-4 weeks; nitrogen at knee-high stage."),
        ("flowering", 0.45, 0.60, "Tasselling and silking: the most water-critical stage. Irrigate if dry."),
        ("grain_filling", 0.60, 0.90, "Keep soil moist; protect cobs from birds."),
        ("harvest", 0.90, 1.00, "Harvest when husks turn dry and a black layer forms at the kernel base."),
    ],
    "harvest_signs": "Husk dry and pale; kernels hard with a black layer at the base.",
    "varieties": [
        {"name": "HQPM 1 (quality protein hybrid)", "days": 100, "tags": ["irrigated", "high_yield"],
         "seasons": ["kharif", "rabi"], "zones": []},
        {"name": "Pusa Vivek QPM 9 Improved", "days": 90, "tags": ["short_duration", "rainfed"],
         "seasons": ["kharif"], "zones": ["himalayan", "nw_plains", "northeast"]},
        {"name": "DHM 117", "days": 110, "tags": ["irrigated", "rainfed"], "seasons": ["kharif", "rabi"],
         "zones": ["central_deccan", "south_coastal"]},
    ],
    "pests": [
        {"name": "Fall armyworm", "kind": "insect", "stages": ["vegetative"],
         "signs": "Ragged holes in whorl leaves; sawdust-like waste inside the whorl.",
         "ipm": "Pheromone traps; crush egg masses; put sand + lime into the whorl; intercrop with pulses.",
         "chemical": "Emamectin benzoate 5 SG or spinetoram 11.7 SC sprayed into the whorl."},
        {"name": "Stem borer", "kind": "insect", "stages": ["vegetative"],
         "signs": "Shot holes in leaves and a dried central shoot.",
         "ipm": "Release Trichogramma; remove and destroy dead hearts.",
         "chemical": "Chlorantraniliprole 18.5 SC if damage is above 10% of plants."},
        {"name": "Turcicum leaf blight", "kind": "disease", "stages": ["vegetative", "flowering"],
         "signs": "Long cigar-shaped grey-brown spots on leaves.",
         "ipm": "Crop rotation; resistant hybrid; remove crop residue.",
         "chemical": "Propiconazole 25 EC at first symptoms."},
    ],
}

_PULSE_STAGES = [
    ("sowing", 0.00, 0.08, "Treat seed with Trichoderma and Rhizobium culture before sowing."),
    ("vegetative", 0.08, 0.42, "Weed once or twice; avoid waterlogging."),
    ("flowering", 0.42, 0.62, "Light irrigation if the soil is dry; do not over-water."),
    ("pod_formation", 0.62, 0.86, "Watch pods for borers; keep bird perches in the field."),
    ("harvest", 0.86, 1.00, "Harvest when most pods turn brown and dry."),
]
_POD_BORER = {"name": "Pod borer (Helicoverpa)", "kind": "insect", "stages": ["flowering", "pod_formation"],
              "signs": "Round holes in pods; green-brown caterpillars feeding inside.",
              "ipm": "T-shaped bird perches; pheromone traps; HaNPV or 5% neem seed kernel extract.",
              "chemical": "Emamectin benzoate 5 SG or chlorantraniliprole 18.5 SC if 1 larva per plant is seen."}
_YMV = {"name": "Yellow mosaic virus", "kind": "disease", "stages": ["vegetative", "flowering"],
        "signs": "Bright yellow patches on leaves; spread by whitefly.",
        "ipm": "Use a resistant variety; pull out infected plants early; yellow sticky traps for whitefly.",
        "chemical": "No cure for the virus. Control whitefly only if many: neem oil, or an approved insecticide from KVK."}
_WILT = {"name": "Wilt", "kind": "disease", "stages": ["vegetative", "flowering"],
         "signs": "Plants droop and dry in patches; split stem shows brown streaks.",
         "ipm": "Wilt-resistant variety; seed treatment with Trichoderma; crop rotation.",
         "chemical": "No spray cures wilt once it starts; prevention by seed treatment only."}

C["chickpea"] = {
    "stages": [("sowing", 0.00, 0.08, "Treat seed with Trichoderma and Rhizobium; sow in cool weather."),
               ("vegetative", 0.08, 0.40, "Nip the growing tips at 30-40 days in irrigated fields for more branches."),
               ("flowering", 0.40, 0.60, "One light irrigation at flowering if the soil is dry."),
               ("pod_formation", 0.60, 0.86, "Main pod borer period: check plants twice a week."),
               ("harvest", 0.86, 1.00, "Harvest when leaves turn yellow-brown and pods rattle.")],
    "harvest_signs": "Leaves yellow-brown and falling; pods dry and rattle when shaken.",
    "varieties": [
        {"name": "JG 11", "days": 100, "tags": ["rainfed", "wilt_resistant"], "seasons": ["rabi"],
         "zones": ["central_deccan", "south_coastal"]},
        {"name": "JAKI 9218", "days": 105, "tags": ["irrigated", "rainfed", "wilt_resistant"], "seasons": ["rabi"],
         "zones": ["central_deccan", "arid"]},
        {"name": "Pusa 372", "days": 135, "tags": ["irrigated", "rainfed"], "seasons": ["rabi"],
         "zones": ["nw_plains", "east_humid", "himalayan"]},
    ],
    "pests": [_POD_BORER, _WILT],
}

C["pigeonpeas"] = {
    "stages": _PULSE_STAGES,
    "harvest_signs": "About 80% of pods turn brown and dry.",
    "varieties": [
        {"name": "ICPL 87119 (Asha)", "days": 175, "tags": ["rainfed", "wilt_resistant"], "seasons": ["kharif"],
         "zones": ["central_deccan", "south_coastal"]},
        {"name": "UPAS 120", "days": 125, "tags": ["short_duration", "irrigated", "rainfed"], "seasons": ["kharif"],
         "zones": ["nw_plains", "east_humid", "arid"]},
    ],
    "pests": [_POD_BORER, _WILT],
}

C["lentil"] = {
    "stages": _PULSE_STAGES,
    "harvest_signs": "Pods turn brown and plants dry; harvest before pods shatter.",
    "varieties": [
        {"name": "IPL 316", "days": 115, "tags": ["rainfed", "rust_resistant"], "seasons": ["rabi"],
         "zones": ["central_deccan", "nw_plains"]},
        {"name": "HUL 57", "days": 120, "tags": ["rainfed", "rust_resistant"], "seasons": ["rabi"],
         "zones": ["east_humid", "nw_plains", "northeast"]},
    ],
    "pests": [{"name": "Rust", "kind": "disease", "stages": ["flowering", "pod_formation"],
               "signs": "Orange-brown powdery spots on leaves and stems.",
               "ipm": "Rust-resistant variety; timely sowing; avoid dense crop.",
               "chemical": "Hexaconazole 5 EC at first symptoms, if the label lists lentil."},
              {"name": "Aphids", "kind": "insect", "stages": ["vegetative", "flowering"],
               "signs": "Small soft insects on tender shoots; sticky leaves.",
               "ipm": "Neem oil spray; ladybird beetles are natural enemies, protect them.",
               "chemical": "Only if heavy: an approved systemic insecticide advised by KVK."},
              _WILT],
}

C["mungbean"] = {
    "stages": _PULSE_STAGES,
    "harvest_signs": "Pods turn black; pick in 2-3 rounds.",
    "varieties": [
        {"name": "IPM 02-3", "days": 65, "tags": ["rainfed", "irrigated", "ymv_resistant"], "seasons": ["kharif", "zaid"],
         "zones": []},
        {"name": "SML 668", "days": 62, "tags": ["irrigated", "short_duration"], "seasons": ["zaid"],
         "zones": ["nw_plains", "central_deccan"]},
    ],
    "pests": [_YMV, _POD_BORER],
}

C["blackgram"] = {
    "stages": _PULSE_STAGES,
    "harvest_signs": "Pods turn black and dry; harvest before they split.",
    "varieties": [
        {"name": "PU 31", "days": 75, "tags": ["rainfed", "irrigated", "ymv_resistant"],
         "seasons": ["kharif", "rabi", "zaid"], "zones": []},
        {"name": "LBG 752", "days": 80, "tags": ["rainfed"], "seasons": ["rabi"],
         "zones": ["central_deccan", "south_coastal"]},
    ],
    "pests": [_YMV, {"name": "Powdery mildew", "kind": "disease", "stages": ["flowering", "pod_formation"],
                     "signs": "White powder on leaves.", "ipm": "Resistant variety; avoid late sowing.",
                     "chemical": "Wettable sulphur 80 WP at first symptoms."}],
}

C["mothbeans"] = {
    "stages": _PULSE_STAGES,
    "harvest_signs": "Pods dry and brown.",
    "varieties": [
        {"name": "RMO 40", "days": 65, "tags": ["rainfed", "drought_tolerant", "short_duration"], "seasons": ["kharif"],
         "zones": ["arid", "nw_plains"]},
    ],
    "pests": [_YMV],
}

C["kidneybeans"] = {
    "stages": _PULSE_STAGES,
    "harvest_signs": "Pods turn yellow and dry; seeds hard.",
    "varieties": [
        {"name": "HUR 15", "days": 120, "tags": ["irrigated"], "seasons": ["rabi"], "zones": ["nw_plains", "east_humid"]},
        {"name": "PDR 14 (Uday)", "days": 125, "tags": ["irrigated"], "seasons": ["rabi"],
         "zones": ["nw_plains", "central_deccan"]},
    ],
    "pests": [{"name": "Bean rust / anthracnose", "kind": "disease", "stages": ["vegetative", "flowering"],
               "signs": "Rusty spots or dark sunken spots on pods and leaves.",
               "ipm": "Healthy seed; crop rotation; avoid overhead watering.",
               "chemical": "A label-approved fungicide advised by KVK."}],
}

C["cotton"] = {
    "stages": [("sowing", 0.00, 0.05, "Sow after good monsoon rain; plant refuge rows for Bt cotton."),
               ("vegetative", 0.05, 0.35, "Weed; watch for sucking pests under leaves."),
               ("flowering", 0.35, 0.55, "Squares and flowers: start pheromone traps for pink bollworm."),
               ("boll_formation", 0.55, 0.80, "Most important stage for pink bollworm; avoid water stress."),
               ("harvest", 0.80, 1.00, "Pick open bolls in 3-4 rounds; end the crop on time (no ratoon).")],
    "harvest_signs": "Bolls fully open with dry fluffy lint; pick in the morning after dew dries.",
    "varieties": [
        {"name": "Bt cotton hybrid (BG-II) approved for your state", "days": 165, "tags": ["rainfed", "irrigated", "high_yield"],
         "seasons": ["kharif"], "zones": []},
        {"name": "Suraj (non-Bt, CICR)", "days": 160, "tags": ["rainfed", "own_seed"], "seasons": ["kharif"],
         "zones": ["central_deccan"]},
    ],
    "pests": [
        {"name": "Pink bollworm", "kind": "insect", "stages": ["flowering", "boll_formation"],
         "signs": "Rosette (twisted) flowers; small holes in bolls; pink larvae inside.",
         "ipm": "Pheromone traps (5 per acre); pluck rosette flowers; end the season on time; destroy stalks.",
         "chemical": "Emamectin benzoate 5 SG only when traps catch 8 or more moths per night for 3 nights."},
        {"name": "Whitefly / jassid", "kind": "insect", "stages": ["vegetative", "flowering"],
         "signs": "Leaves curl, turn yellow or reddish at edges; sticky honeydew.",
         "ipm": "Yellow sticky traps; neem oil 1500 ppm; avoid early pyrethroid sprays.",
         "chemical": "Flonicamid 50 WG or diafenthiuron 50 WP if above threshold."},
    ],
}

C["jute"] = {
    "stages": [("sowing", 0.00, 0.08, "Sow in line after pre-monsoon showers."),
               ("vegetative", 0.08, 0.70, "Thin plants; weed twice; top-dress nitrogen."),
               ("flowering", 0.70, 0.85, "Best fibre: harvest at the small-pod stage."),
               ("harvest", 0.85, 1.00, "Cut, then ret bundles in clean slow-moving water for 15-20 days.")],
    "harvest_signs": "Early pod stage; lower leaves start turning yellow.",
    "varieties": [
        {"name": "JRO 204 (Suren)", "days": 120, "tags": ["rainfed", "high_yield"], "seasons": ["kharif", "zaid"],
         "zones": ["east_humid", "northeast"]},
        {"name": "JRO 524 (Navin)", "days": 125, "tags": ["rainfed"], "seasons": ["kharif", "zaid"],
         "zones": ["east_humid", "northeast"]},
    ],
    "pests": [{"name": "Jute semilooper", "kind": "insect", "stages": ["vegetative"],
               "signs": "Caterpillars eat the top leaves; plants look torn.",
               "ipm": "Hand-pick larvae; neem seed extract; protect birds.",
               "chemical": "Only if severe: an approved insecticide advised by KVK."},
              {"name": "Stem rot", "kind": "disease", "stages": ["vegetative"],
               "signs": "Black patches on the stem; plants break.",
               "ipm": "Seed treatment with Trichoderma; remove infected plants; good drainage.",
               "chemical": "A label-approved fungicide advised by KVK."}],
}

_MELON_STAGES = [("sowing", 0.00, 0.10, "Sow on raised beds or pits with farmyard manure."),
                 ("vining", 0.10, 0.45, "Mulch; light irrigation every 4-6 days; weed."),
                 ("flowering", 0.45, 0.60, "Keep bees safe: no insecticide sprays in the morning."),
                 ("fruiting", 0.60, 0.90, "Reduce watering near ripening for sweeter fruit."),
                 ("harvest", 0.90, 1.00, "Harvest ripe fruit in the morning.")]
_FRUIT_FLY = {"name": "Fruit fly", "kind": "insect", "stages": ["fruiting"],
              "signs": "Rotting spots on fruit; maggots inside.",
              "ipm": "Cue-lure traps; collect and bury fallen fruit; cover fruit with paper bags.",
              "chemical": "Bait spray (jaggery + approved insecticide) only on border plants, as advised by KVK."}
_CUC_MILDEW = {"name": "Powdery mildew", "kind": "disease", "stages": ["vining", "flowering"],
               "signs": "White powder on leaves.",
               "ipm": "Resistant variety; wider spacing; remove infected leaves.",
               "chemical": "Hexaconazole 5 EC at first symptoms. Avoid sulphur on melons in hot weather (it burns leaves)."}
C["watermelon"] = {"stages": _MELON_STAGES,
                   "harvest_signs": "Tendril near the fruit dries; dull sound when tapped; ground spot turns yellow.",
                   "varieties": [{"name": "Sugar Baby", "days": 85, "tags": ["irrigated", "short_duration"], "seasons": ["zaid", "rabi"], "zones": []},
                                 {"name": "Arka Manik", "days": 100, "tags": ["irrigated", "disease_resistant"], "seasons": ["zaid", "kharif"],
                                  "zones": ["central_deccan", "south_coastal"]}],
                   "pests": [_FRUIT_FLY, _CUC_MILDEW]}
C["muskmelon"] = {"stages": _MELON_STAGES,
                  "harvest_signs": "Fruit slips easily from the stalk; strong sweet smell.",
                  "varieties": [{"name": "Hara Madhu", "days": 90, "tags": ["irrigated"], "seasons": ["zaid"], "zones": ["nw_plains"]},
                                {"name": "Pusa Sharbati", "days": 85, "tags": ["irrigated", "short_duration"], "seasons": ["zaid"], "zones": []}],
                  "pests": [_FRUIT_FLY, _CUC_MILDEW]}

# ------------------------------------------------------------------ fruit and plantation crops
# stages use day offsets from planting (unit "days"), years for trees.
def _tree(first_fruit_years: int, flower_note: str):
    y = 365
    return [("planting", 0, 30, "Plant healthy grafted / certified saplings at the start of the rains; water regularly."),
            ("establishment", 30, y, "Basin watering, mulching and weeding; protect young plants from cattle."),
            ("juvenile", y, (first_fruit_years - 1) * y, "Training and pruning to build a strong frame; intercrop with pulses."),
            ("flowering", (first_fruit_years - 1) * y, first_fruit_years * y - 60, flower_note),
            ("harvest", first_fruit_years * y - 60, first_fruit_years * y + 60, "First harvest; yields rise every year after this.")]

C["mango"] = {"perennial": True, "stages": _tree(4, "Flowering (Jan-Mar each year): watch for hoppers and powdery mildew."),
              "harvest_signs": "Fruit shoulders rise, skin colour changes, a fruit or two drops naturally.",
              "varieties": [{"name": "Dashehari", "days": 1460, "tags": [], "zones": ["nw_plains", "east_humid"]},
                            {"name": "Alphonso", "days": 1460, "tags": ["premium_price"], "zones": ["central_deccan", "south_coastal"]},
                            {"name": "Banganapalli", "days": 1460, "tags": [], "zones": ["central_deccan", "south_coastal"]},
                            {"name": "Amrapali", "days": 1095, "tags": ["dwarf"], "zones": []}],
              "pests": [{"name": "Mango hopper", "kind": "insect", "stages": ["flowering"],
                         "signs": "Flowers dry and drop; sticky leaves with black sooty mould.",
                         "ipm": "Prune dense branches for sunlight; neem oil at panicle emergence.",
                         "chemical": "Imidacloprid 17.8 SL at panicle emergence, if many hoppers."},
                        {"name": "Powdery mildew", "kind": "disease", "stages": ["flowering"],
                         "signs": "White powder on flowers and young fruit.", "ipm": "Remove infected panicles.",
                         "chemical": "Wettable sulphur 80 WP at early flowering."}]}
C["banana"] = {"perennial": True,
               "stages": [("planting", 0, 30, "Plant tissue-culture plants in pits with farmyard manure."),
                          ("vegetative", 30, 210, "Drip or regular irrigation; give potash; remove side suckers."),
                          ("flowering", 210, 270, "Bunch emerges: remove the male bud after the last hand opens."),
                          ("fruiting", 270, 330, "Prop the plant; cover the bunch with a sleeve."),
                          ("harvest", 330, 365, "Harvest when fingers are round and ridges disappear.")],
               "harvest_signs": "Fingers plump and round; angles (ridges) on fingers disappear.",
               "varieties": [{"name": "Grand Naine (G-9)", "days": 365, "tags": ["irrigated", "high_yield"], "zones": []},
                             {"name": "Nendran", "days": 330, "tags": ["irrigated"], "zones": ["south_coastal"]}],
               "pests": [{"name": "Panama wilt", "kind": "disease", "stages": ["vegetative"],
                          "signs": "Leaves yellow from the edges and hang down; stem splits.",
                          "ipm": "Disease-free tissue-culture plants; good drainage; crop rotation.",
                          "chemical": "No cure; remove and destroy infected plants."},
                         {"name": "Sigatoka leaf spot", "kind": "disease", "stages": ["vegetative", "flowering"],
                          "signs": "Yellow streaks that turn into brown spots on leaves.",
                          "ipm": "Remove and burn spotted leaves; good spacing.",
                          "chemical": "Propiconazole 25 EC with mineral oil, as per label."}]}
C["papaya"] = {"perennial": True,
               "stages": [("planting", 0, 45, "Raise seedlings, transplant at 45 days; keep 1 male per 10 female plants."),
                          ("vegetative", 45, 150, "Light irrigation; never let water stand near the stem."),
                          ("flowering", 150, 210, "Remove extra male plants; give potash."),
                          ("fruiting", 210, 270, "Support plants against wind."),
                          ("harvest", 270, 330, "Harvest when yellow streaks appear on the fruit; continues for 2 years.")],
               "harvest_signs": "Light yellow streaks on green skin; milky latex becomes watery.",
               "varieties": [{"name": "Red Lady (786)", "days": 300, "tags": ["irrigated", "high_yield"], "zones": []},
                             {"name": "Pusa Nanha", "days": 300, "tags": ["dwarf"], "zones": []}],
               "pests": [{"name": "Papaya ring spot virus", "kind": "disease", "stages": ["vegetative", "flowering"],
                          "signs": "Mottled leaves; rings on fruit.",
                          "ipm": "Grow maize as a border crop; remove infected plants; control aphids with neem oil.",
                          "chemical": "No cure for the virus."},
                         {"name": "Papaya mealybug", "kind": "insect", "stages": ["vegetative", "fruiting"],
                          "signs": "White cotton-like insects on leaves and fruit.",
                          "ipm": "Release the parasitoid Acerophagus papayae (from KVK); wash with water spray.",
                          "chemical": "Only if severe: an approved insecticide advised by KVK."}]}
C["apple"] = {"perennial": True, "stages": _tree(4, "Flowering (Mar-Apr): keep bee boxes for pollination."),
              "harvest_signs": "Seeds turn brown; fruit separates easily with a twist.",
              "varieties": [{"name": "Royal Delicious", "days": 1460, "tags": [], "zones": ["himalayan"]},
                            {"name": "Gala (on M9 rootstock)", "days": 1095, "tags": ["high_density"], "zones": ["himalayan"]}],
              "pests": [{"name": "Apple scab", "kind": "disease", "stages": ["flowering"],
                         "signs": "Olive-black spots on leaves and fruit.", "ipm": "Collect and destroy fallen leaves.",
                         "chemical": "Captan 50 WP from green-tip stage, as per state spray schedule."}]}
C["grapes"] = {"perennial": True, "stages": _tree(2, "Pruning and flowering: protect from downy mildew in humid weather."),
               "harvest_signs": "Berries soft and sweet; seeds brown (in seeded types).",
               "varieties": [{"name": "Thompson Seedless", "days": 730, "tags": ["premium_price"], "zones": ["central_deccan"]},
                             {"name": "Sharad Seedless", "days": 730, "tags": [], "zones": ["central_deccan"]}],
               "pests": [{"name": "Downy mildew", "kind": "disease", "stages": ["flowering"],
                          "signs": "Yellow oily spots on top of leaves, white growth below.",
                          "ipm": "Good canopy air flow; remove infected shoots.",
                          "chemical": "Bordeaux mixture 1% or metalaxyl + mancozeb, as per label."},
                         {"name": "Powdery mildew", "kind": "disease", "stages": ["flowering", "harvest"],
                          "signs": "White powder on berries and leaves.", "ipm": "Open canopy.",
                          "chemical": "Wettable sulphur 80 WP."}]}
C["pomegranate"] = {"perennial": True, "stages": _tree(3, "Choose one flowering season (bahar) and rest the plant before it."),
                    "harvest_signs": "Fruit skin turns red-yellow and metallic sound when tapped.",
                    "varieties": [{"name": "Bhagwa", "days": 1095, "tags": ["drought_tolerant", "premium_price"], "zones": []}],
                    "pests": [{"name": "Bacterial blight", "kind": "disease", "stages": ["flowering", "harvest"],
                               "signs": "Oily dark spots on leaves and cracked spots on fruit.",
                               "ipm": "Disease-free saplings; prune and burn infected parts; sanitise tools.",
                               "chemical": "Copper oxychloride 50 WP or Bordeaux mixture, as per label."},
                              {"name": "Fruit borer", "kind": "insect", "stages": ["harvest"],
                               "signs": "Holes in fruit with rotting inside.",
                               "ipm": "Bag the fruit; remove damaged fruit.", "chemical": "An approved insecticide advised by KVK."}]}
C["orange"] = {"perennial": True, "stages": _tree(4, "Flowering: avoid water stress; feed micronutrients (zinc)."),
               "harvest_signs": "Fruit fully coloured and sweet; check a sample first.",
               "varieties": [{"name": "Nagpur mandarin", "days": 1460, "tags": [], "zones": ["central_deccan"]},
                             {"name": "Khasi mandarin", "days": 1460, "tags": [], "zones": ["northeast"]}],
               "pests": [{"name": "Citrus psylla / greening", "kind": "insect", "stages": ["flowering"],
                          "signs": "Curled new leaves; blotchy yellow leaves; small lopsided fruit.",
                          "ipm": "Disease-free nursery plants; neem oil on new flush; remove infected trees.",
                          "chemical": "An approved insecticide on new flush, as advised by KVK."}]}
C["coconut"] = {"perennial": True, "stages": _tree(6, "Flowering starts: regular watering in dry months."),
                "harvest_signs": "Nuts mature at about 12 months after flowering; harvest every 45-60 days.",
                "varieties": [{"name": "West Coast Tall", "days": 2190, "tags": ["rainfed"], "zones": ["south_coastal"]},
                              {"name": "Chowghat Orange Dwarf", "days": 1460, "tags": ["dwarf", "tender_nut"], "zones": []}],
                "pests": [{"name": "Rhinoceros beetle", "kind": "insect", "stages": ["juvenile", "flowering"],
                           "signs": "V-shaped cuts on opened leaves; holes in the crown.",
                           "ipm": "Hook out beetles; fill leaf axils with neem cake + sand; keep manure pits clean.",
                           "chemical": "Not usually needed."},
                          {"name": "Red palm weevil", "kind": "insect", "stages": ["juvenile", "flowering"],
                           "signs": "Brown liquid oozing from holes in the trunk; crown wilts.",
                           "ipm": "Pheromone traps; avoid wounds on the trunk.",
                           "chemical": "Trunk treatment only by a trained person, as advised by KVK."}]}
C["coffee"] = {"perennial": True, "stages": _tree(4, "Blossom after the first summer showers: blossom irrigation helps."),
               "harvest_signs": "Cherries turn fully red; pick ripe cherries in rounds.",
               "varieties": [{"name": "Arabica Selection 795", "days": 1460, "tags": ["shade"], "zones": ["south_coastal"]},
                             {"name": "Robusta CxR", "days": 1460, "tags": [], "zones": ["south_coastal"]}],
               "pests": [{"name": "White stem borer (Arabica)", "kind": "insect", "stages": ["juvenile", "flowering"],
                          "signs": "Ridges on the stem; yellowing and wilting plants.",
                          "ipm": "Keep proper shade; trace and remove infested plants; scrub the main stem.",
                          "chemical": "As advised by the Coffee Board."},
                         {"name": "Leaf rust", "kind": "disease", "stages": ["flowering"],
                          "signs": "Orange powder under leaves.", "ipm": "Resistant selections; shade management.",
                          "chemical": "Bordeaux mixture 1% before and after monsoon."}]}

ANNUAL = {k for k, v in C.items() if not v.get("perennial")}


def pick_variety(crop: str, zone: str | None, season: str | None, irrigated: bool):
    """Score each variety for this farm and return them best-first with reasons."""
    out = []
    for v in C[crop]["varieties"]:
        score, why = 0.0, []
        if not v.get("zones") or (zone and zone in v["zones"]):
            score += 2; why.append("suits your region")
        if season and v.get("seasons") and season in v["seasons"]:
            score += 1.5; why.append(f"suits {season} season")
        elif season and v.get("seasons"):
            score -= 2
        tags = v["tags"]
        if irrigated and "irrigated" in tags:
            score += 1; why.append("good with canal / borewell water")
        if not irrigated and "rainfed" in tags:
            score += 1.5; why.append("does well on rain alone")
        if not irrigated and "drought_tolerant" in tags and zone in ("arid", "central_deccan", "nw_plains"):
            score += 1; why.append("tolerates dry spells")
        if not irrigated and zone in ("east_humid", "northeast") and "flood_tolerant" in tags:
            score += 1.2; why.append("survives flooding")
        for tag, text in (("wilt_resistant", "resists wilt"), ("ymv_resistant", "resists yellow mosaic"),
                          ("rust_resistant", "resists rust"), ("disease_resistant", "resists major diseases"),
                          ("short_duration", "short duration"), ("high_yield", "high yield"),
                          ("premium_price", "fetches a premium price")):
            if tag in tags:
                score += 0.3; why.append(text)
        out.append({"name": v["name"], "days": v["days"], "score": round(score, 2), "why": why})
    out.sort(key=lambda x: -x["score"])
    return out


def build_plan(crop: str, zone: str | None, season: str | None, irrigated: bool, sowing: date,
               today: date | None = None) -> dict:
    if crop not in C:
        raise KeyError(crop)
    today = today or date.today()
    info = C[crop]
    varieties = pick_variety(crop, zone, season, irrigated)
    best = varieties[0]
    perennial = bool(info.get("perennial"))
    duration = best["days"]

    stages = []
    n_stages = len(info["stages"])
    for i, (key, a, b, task) in enumerate(info["stages"]):
        if perennial:
            start, end = sowing + timedelta(days=a), sowing + timedelta(days=b)
        else:
            start, end = sowing + timedelta(days=round(a * duration)), sowing + timedelta(days=round(b * duration))
        stages.append({"key": key, "start": start.isoformat(), "end": end.isoformat(), "task": task,
                       "current": start <= today < end or (i == n_stages - 1 and today == end)})
    by_key = {s["key"]: s for s in stages}

    pests = []
    for p in info["pests"]:
        keys = [k for k in p["stages"] if k in by_key]
        if not keys:
            continue
        pests.append({**{k: p[k] for k in ("name", "kind", "signs", "ipm", "chemical")},
                      "stages": keys, "watch_from": by_key[keys[0]]["start"], "watch_to": by_key[keys[-1]]["end"]})
    pests.sort(key=lambda p: p["watch_from"])

    h = by_key["harvest"]
    harvest_end = date.fromisoformat(h["end"]) + timedelta(days=0 if perennial else 7)
    return {
        "crop": crop, "perennial": perennial, "sowing_date": sowing.isoformat(),
        "variety": best, "alternatives": varieties[1:3], "duration_days": duration,
        "stages": stages, "pests": pests,
        "harvest": {"from": h["start"], "to": harvest_end.isoformat(), "signs": info["harvest_signs"]},
        "safety": SAFETY, "kcc": KCC,
        "note": "Example public varieties; confirm seed availability with your KVK or state seed centre.",
    }
