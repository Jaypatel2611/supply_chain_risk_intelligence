#!/usr/bin/env python3
"""
Generate a synthetic_suppliers.json file with 500 Indian suppliers.
Used for pre-seeding or demo data generation.

Usage:
    python scripts/generate_suppliers.py
    python scripts/generate_suppliers.py --count 200 --output datasets/raw/suppliers.json
"""
import json
import random
import argparse
from pathlib import Path

CITIES = [
    ("Surat", "Gujarat", 72.8311, 21.1702),
    ("Mumbai", "Maharashtra", 72.8777, 19.0760),
    ("Pune", "Maharashtra", 73.8567, 18.5204),
    ("Ahmedabad", "Gujarat", 72.5714, 23.0225),
    ("Chennai", "Tamil Nadu", 80.2707, 13.0827),
    ("Bengaluru", "Karnataka", 77.5946, 12.9716),
    ("Hyderabad", "Telangana", 78.4867, 17.3850),
    ("Coimbatore", "Tamil Nadu", 76.9558, 11.0168),
    ("Ludhiana", "Punjab", 75.8573, 30.9010),
    ("Kanpur", "Uttar Pradesh", 80.3461, 26.4499),
    ("Nashik", "Maharashtra", 73.7898, 19.9975),
    ("Jamshedpur", "Jharkhand", 86.1846, 22.8046),
    ("Rajkot", "Gujarat", 70.8022, 22.3039),
    ("Vadodara", "Gujarat", 73.1812, 22.3072),
    ("Noida", "Uttar Pradesh", 77.3910, 28.5355),
    ("Kolkata", "West Bengal", 88.3639, 22.5726),
    ("Delhi NCR", "Delhi", 77.1025, 28.7041),
    ("Indore", "Madhya Pradesh", 75.8577, 22.7196),
    ("Bhopal", "Madhya Pradesh", 77.4126, 23.2599),
    ("Kochi", "Kerala", 76.2673, 9.9312),
]

CATEGORIES = [
    "Textile", "Electronics", "Packaging", "Chemicals",
    "Automotive", "Pharmaceutical", "Steel & Metal", "Plastics & Rubber",
    "Food & Beverage", "Other",
]

CATEGORY_COMMODITIES = {
    "Textile": ["cotton fabric", "woven labels", "yarn", "dyed fabric", "synthetic fiber"],
    "Electronics": ["PCB assembly", "semiconductors", "connectors", "capacitors", "resistors"],
    "Packaging": ["corrugated boxes", "plastic containers", "labels", "shrink wrap", "cartons"],
    "Chemicals": ["industrial solvent", "adhesive", "coating material", "polymer", "acid"],
    "Automotive": ["brake components", "engine parts", "fasteners", "rubber seals", "bearings"],
    "Pharmaceutical": ["API", "excipients", "packaging foil", "glass vials", "capsules"],
    "Steel & Metal": ["steel coils", "alloy bars", "forged parts", "castings", "pipes"],
    "Plastics & Rubber": ["PVC granules", "rubber sheets", "moulded parts", "gaskets", "foam"],
    "Food & Beverage": ["spices", "grains", "packaging material", "flavoring", "sugar"],
    "Other": ["miscellaneous components", "tooling", "consumables"],
}

PREFIXES = [
    "Bharat", "India", "National", "Premier", "Apex", "Global", "Star", "Super",
    "Modern", "Advanced", "United", "Allied", "Reliable", "Quality", "Standard",
]

SUFFIXES = ["Pvt Ltd", "Industries", "Manufacturing Co", "Enterprises", "Works", "Corporation"]

CERTS = ["ISO9001", "ISO14001", "IATF16949", "GMP", "FSSC22000", "SA8000", "BRC"]


def make_supplier(i: int) -> dict:
    city, state, lng, lat = random.choice(CITIES)
    # Add slight coordinate jitter so pins don't overlap
    lng += random.uniform(-0.3, 0.3)
    lat += random.uniform(-0.3, 0.3)

    category = random.choice(CATEGORIES)
    commodities = random.sample(CATEGORY_COMMODITIES[category], k=min(2, len(CATEGORY_COMMODITIES[category])))
    score = round(random.uniform(10, 95), 1)
    prev = round(max(0, score + random.uniform(-12, 12)), 1)

    return {
        "name": f"{random.choice(PREFIXES)} {category.split()[0]} {random.choice(SUFFIXES)}",
        "tier": random.randint(1, 3),
        "category": category,
        "commodities": commodities,
        "location": {
            "city": city,
            "state": state,
            "country": "IN",
            "coordinates": {"type": "Point", "coordinates": [round(lng, 4), round(lat, 4)]},
        },
        "criticality": random.choice(["critical", "high", "medium", "medium", "low", "low"]),
        "isSingleSource": random.random() < 0.15,
        "performance": {
            "onTimeDeliveryRate": round(random.uniform(0.55, 0.99), 3),
            "qualityRejectionRate": round(random.uniform(0.003, 0.09), 4),
            "avgLeadTimeDays": random.randint(5, 60),
            "totalPOs": random.randint(5, 300),
        },
        "riskScore": {
            "current": score,
            "previous": prev,
            "trend": "increasing" if score > prev + 2 else "decreasing" if score < prev - 2 else "stable",
        },
        "annualSpendINR": random.randint(200000, 25000000),
        "certifications": random.sample(CERTS, k=random.randint(0, 2)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=500)
    parser.add_argument("--output", default="datasets/raw/synthetic_suppliers.json")
    args = parser.parse_args()

    suppliers = [make_supplier(i) for i in range(args.count)]

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(suppliers, indent=2))

    print(f"✅ Generated {len(suppliers)} suppliers → {output_path}")


if __name__ == "__main__":
    main()
