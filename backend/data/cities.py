# Programmatic mock dataset generator for ~75 Indian cities.
# Purpose: compact, deterministic mock data without huge manual lists.

CITY_NAMES = [
    "delhi","mumbai","kolkata","chennai","bengaluru","hyderabad","pune","jaipur",
    "ahmedabad","lucknow","surat","kanpur","nagpur","indore","bhopal","goa",
    "udaipur","jodhpur","shimla","manali","nainital","mussoorie","rishikesh","haridwar",
    "darjeeling","gangtok","coorg","munnar","ooty","kochi","varanasi","agra",
    "amritsar","chandigarh","dehradun","jaisalmer","kutch","khajuraho","tirupati","rameswaram",
    "kodaikanal","lonavala","mahabaleshwar","puri","mysuru","raipur","ranchi","patna",
    "guwahati","shillong","bhubaneswar","madurai","tiruchirappalli","hubli","thane","bhopal",
    "meerut","allahabad","agra2","nashik","aurangabad","ajmer","jhansi","varanasi2","gwalior",
    "srinagar","leh","amaravati","vellore","salem","kozhikode","tirunelveli","shirdi","alwar"
]

CITY_DATA = {}

for city in CITY_NAMES:
    base = (sum(ord(c) for c in city) % 5000) + 1500
    CITY_DATA[city] = {
        "flights": [
            {"option": f"IndiGo {city[:3].upper()}-101", "price": base + 300},
            {"option": f"Vistara {city[:3].upper()}-202", "price": base + 700},
            {"option": f"SpiceJet {city[:3].upper()}-303", "price": base + 1200}
        ],
        "hotels": [
            {"name": f"{city.capitalize()} Grand", "price": base//2, "rating": 4.3},
            {"name": f"{city.capitalize()} Residency", "price": base//3, "rating": 4.0},
            {"name": f"Comfort {city.capitalize()}", "price": base//4, "rating": 3.8}
        ],
        "activities": [
            {"name": f"Main Sightseeing in {city.capitalize()}", "price": 300, "type": "history"},
            {"name": f"Local Food Walk in {city.capitalize()}", "price": 700, "type": "food"},
            {"name": f"Cultural Show at {city.capitalize()}", "price": 500, "type": "culture"}
        ]
    }

# default fallback
CITY_DATA["default"] = CITY_DATA.get("delhi")
