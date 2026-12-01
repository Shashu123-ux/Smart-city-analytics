import csv
import random
import os
import json
from datetime import datetime, timedelta

# ============================================================
# CONFIGURATION
# ============================================================

DATA_DIR = "data"
OUTPUT_DIR = "output"
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

OUTPUT_FILE = os.path.join(DATA_DIR, "smart_city_large.csv")
TOTAL_RECORDS = 50000

# Major Indian Cities with real Geographic Coordinates & Baseline IoT Benchmarks
CITY_METADATA = {
    "Bengaluru":  {"lat": 12.9716, "lon": 77.5946, "traffic": 75, "pollution": 65, "energy": 420},
    "Mumbai":     {"lat": 19.0760, "lon": 72.8777, "traffic": 85, "pollution": 75, "energy": 500},
    "Delhi":      {"lat": 28.6139, "lon": 77.2090, "traffic": 90, "pollution": 85, "energy": 570},
    "Pune":       {"lat": 18.5204, "lon": 73.8567, "traffic": 60, "pollution": 55, "energy": 340},
    "Hyderabad":  {"lat": 17.3850, "lon": 78.4867, "traffic": 70, "pollution": 62, "energy": 390},
    "Chennai":    {"lat": 13.0827, "lon": 80.2707, "traffic": 72, "pollution": 65, "energy": 410},
    "Kolkata":    {"lat": 22.5726, "lon": 88.3639, "traffic": 82, "pollution": 78, "energy": 460},
    "Ahmedabad":  {"lat": 23.0225, "lon": 72.5714, "traffic": 65, "pollution": 58, "energy": 370},
    "Jaipur":     {"lat": 26.9124, "lon": 75.7873, "traffic": 55, "pollution": 50, "energy": 300},
    "Surat":      {"lat": 21.1702, "lon": 72.8311, "traffic": 62, "pollution": 56, "energy": 350}
}

cities = list(CITY_METADATA.keys())
start_date = datetime(2025, 1, 1)

print("=" * 65)
print(f"🏙️  GENERATING {TOTAL_RECORDS:,} IOT TELEMETRY RECORDS WITH GEOLOCATION")
print("=" * 65)

# ============================================================
# WRITE RAW IOT TELEMETRY TO CSV
# ============================================================

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow([
        "city",
        "latitude",
        "longitude",
        "date",
        "time",
        "traffic_level",
        "pollution_level",
        "temperature",
        "humidity",
        "energy_consumption",
        "water_consumption",
        "waste_generated",
        "vehicle_count"
    ])

    for _ in range(TOTAL_RECORDS):
        city = random.choice(cities)
        meta = CITY_METADATA[city]

        date = start_date + timedelta(days=random.randint(0, 364))
        hour = random.randint(0, 23)
        minute = random.randint(0, 59)

        # Diurnal rush hour multipliers (8-10 AM, 5-8 PM)
        is_rush = hour in [8, 9, 10, 17, 18, 19, 20]
        peak_traffic = 16 if is_rush else -6
        peak_pollution = 10 if is_rush else -4

        # Environmental & Vehicular Simulation
        traffic = max(5, min(100, meta["traffic"] + peak_traffic + random.randint(-12, 12)))
        pollution = max(10, min(100, meta["pollution"] + peak_pollution + random.randint(-10, 10)))
        
        # Diurnal temperature cycle: hotter mid-day
        temp_base = 25 + 6 if (11 <= hour <= 16) else 23 - 3
        temperature = round(temp_base + random.uniform(-4, 7), 1)
        humidity = round(max(20, min(95, 75 - (temperature - 20) * 1.5 + random.uniform(-8, 8))), 1)

        energy = max(100, meta["energy"] + (18 if is_rush else -15) + random.randint(-40, 40))
        water = max(50, random.randint(120, 550))
        waste = round(random.uniform(40, 420), 2)
        vehicles = max(100, int(traffic * random.uniform(85, 140)))

        writer.writerow([
            city,
            meta["lat"],
            meta["lon"],
            date.strftime("%Y-%m-%d"),
            f"{hour:02d}:{minute:02d}",
            traffic,
            pollution,
            temperature,
            humidity,
            energy,
            water,
            waste,
            vehicles
        ])

print(f"✅ Raw IoT dataset generated successfully: {OUTPUT_FILE}")
print(f"   Total records: {TOTAL_RECORDS:,}")
print(f"   Fields: 13 columns including real GPS coordinates")
