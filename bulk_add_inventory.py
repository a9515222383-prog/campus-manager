"""Bulk add inventory items to the database"""
import os
os.environ['FLASK_ENV'] = 'development'

from app import create_app, db
from app.models.hostel import Hostel
from app.models.mess import MessInventory

app = create_app('development')

# Inventory data organized by category
INVENTORY_DATA = {
    "grains": [
        "Regular Rice", "Sona Masoori Rice", "Basmati Rice", "Brown Rice",
        "Wheat", "Wheat Flour (Atta)", "Maida", "Rava / Sooji",
        "Bombay Rava", "Rice Rava", "Jowar", "Bajra", "Ragi Flour",
        "Corn Flour", "Besan", "Poha / Atukulu", "Vermicelli / Semiya",
        "Broken Wheat / Dalia", "Sabudana / Saggubiyyam", "Oats"
    ],
    "pulses": [
        "Toor Dal / Kandi Pappu", "Moong Dal / Pesara Pappu", "Urad Dal / Minapappu",
        "Chana Dal / Senaga Pappu", "Masoor Dal", "Whole Green Gram / Pesalu",
        "Black Gram / Minumulu", "Chickpeas / Senagalu", "Kabuli Chana",
        "Rajma", "Black-eyed Peas / Alasandalu", "Dry Peas",
        "Horse Gram / Ulavalu", "Green Peas (Dry)", "Soya Chunks"
    ],
    "spices": [
        "Turmeric Powder", "Red Chilli Powder", "Coriander Powder",
        "Cumin Seeds / Jeera", "Mustard Seeds / Aavalu", "Black Pepper",
        "Garam Masala", "Biryani Masala", "Sambar Powder", "Rasam Powder",
        "Chicken Masala", "Kitchen King Masala", "Pav Bhaji Masala",
        "Cumin Powder", "Fenugreek Seeds / Menthulu", "Dry Red Chillies",
        "Cloves / Lavangalu", "Cinnamon / Dalchina Chekka", "Cardamom / Yelakulu",
        "Bay Leaves / Biryani Aaku", "Fennel Seeds / Sompu", "Asafoetida / Hing",
        "Ajwain / Vamu", "Tamarind / Chintapandu", "Ginger-Garlic Paste",
        "Kasuri Methi", "Cooking Salt", "Rock Salt"
    ],
    "vegetables": [
        "Potato", "Onion", "Tomato", "Green Chilli", "Carrot", "Cabbage",
        "Cauliflower", "Beans", "Brinjal / Vankaya", "Ladies Finger / Bendakaya",
        "Bottle Gourd / Sorakaya", "Bitter Gourd / Kakarakaya", "Ridge Gourd / Beerakaya",
        "Drumstick / Munagakaya", "Pumpkin / Gummadikaya", "Cucumber / Dosakaya",
        "Beetroot", "Radish / Mullangi", "Green Peas", "Capsicum", "Raw Banana",
        "Sweet Potato", "Spinach / Palakura", "Amaranthus / Thotakura",
        "Coriander Leaves", "Mint Leaves", "Curry Leaves", "Ginger", "Garlic",
        "Lemon", "Spring Onion", "Chow Chow", "Snake Gourd / Potlakaya",
        "Cluster Beans / Goru Chikkudu", "Green Papaya"
    ],
    "fruits": [
        "Banana", "Apple", "Orange", "Sweet Lime / Mosambi", "Papaya",
        "Watermelon", "Muskmelon", "Guava", "Pomegranate", "Grapes",
        "Pineapple", "Mango", "Sapota / Chikoo", "Pear", "Sweet Tamarind",
        "Lemon", "Coconut", "Dates"
    ],
    "dairy": [
        "Milk", "Toned Milk", "Full Cream Milk", "Curd / Perugu",
        "Buttermilk / Majjiga", "Butter", "Ghee", "Paneer", "Cheese",
        "Cheese Slices", "Milk Powder", "Cream", "Flavoured Milk",
        "Lassi", "Yogurt"
    ]
}

# Default units for each category
CATEGORY_UNITS = {
    "grains": "kg",
    "pulses": "kg",
    "spices": "kg",
    "vegetables": "kg",
    "fruits": "kg",
    "dairy": "liters"
}

# Default reorder levels
CATEGORY_REORDER_LEVELS = {
    "grains": 50.0,
    "pulses": 25.0,
    "spices": 5.0,
    "vegetables": 20.0,
    "fruits": 15.0,
    "dairy": 20.0
}

def map_category_name(category):
    """Map our categories to form categories"""
    mapping = {
        "pulses": "grains",  # Form doesn't have pulses, use grains
        "fruits": "other"    # Form doesn't have fruits, use other
    }
    return mapping.get(category, category)

with app.app_context():
    # Get the first hostel (or create one if none exists)
    hostel = Hostel.query.first()
    
    if not hostel:
        print("❌ No hostels found in database!")
        print("Please create a hostel first.")
        exit(1)
    
    print(f"Adding inventory items to: {hostel.name}")
    print("=" * 80)
    
    added_count = 0
    skipped_count = 0
    
    for category, items in INVENTORY_DATA.items():
        print(f"\n📦 Category: {category.upper()}")
        print("-" * 80)
        
        form_category = map_category_name(category)
        unit = CATEGORY_UNITS[category]
        reorder_level = CATEGORY_REORDER_LEVELS[category]
        
        for item_name in items:
            # Check if item already exists
            existing = MessInventory.query.filter_by(
                hostel_id=hostel.id,
                item_name=item_name
            ).first()
            
            if existing:
                print(f"  ⏭️  Skipped: {item_name} (already exists)")
                skipped_count += 1
                continue
            
            # Create new inventory item with 0 quantity (needs to be stocked)
            inventory_item = MessInventory(
                hostel_id=hostel.id,
                item_name=item_name,
                category=form_category,
                quantity=0.0,
                unit=unit,
                reorder_level=reorder_level
            )
            
            db.session.add(inventory_item)
            print(f"  ✅ Added: {item_name}")
            added_count += 1
    
    # Commit all changes
    db.session.commit()
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"✅ Added: {added_count} items")
    print(f"⏭️  Skipped: {skipped_count} items (already existed)")
    print(f"📊 Total in database: {MessInventory.query.count()} items")
    print("=" * 80)
    
    print("\n✅ Inventory items added successfully!")
    print(f"🏢 Hostel: {hostel.name}")
    print("\nNote: All items are added with 0 quantity.")
    print("Please update quantities as you stock items.")
