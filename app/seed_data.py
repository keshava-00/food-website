import sqlite3
from datetime import datetime

from werkzeug.security import generate_password_hash


SEED_ADMIN_EMAIL = (  # Provided by user
    # If you want to override, set SEED_ADMIN_EMAIL / SEED_ADMIN_PASSWORD in env vars.
    __import__("os").environ.get("SEED_ADMIN_EMAIL")
    or "keshavamurthib00@gmai.com"
)
SEED_ADMIN_PASSWORD = (  # Provided by user
    __import__("os").environ.get("SEED_ADMIN_PASSWORD") or "Keshav@123"
)


def seed_admin_and_foods(conn: sqlite3.Connection) -> None:
    """
    Seeds:
    - initial admin user
    - 50+ foods (veg + non-veg)
    """
    # Always call seed_foods: it inserts if foods table is empty,
    # and it backfills missing `image` values for existing rows.
    seed_foods(conn)
    seed_admin(conn)


def seed_admin(conn: sqlite3.Connection) -> None:
    cur = conn.execute("SELECT id FROM users WHERE email = ? LIMIT 1;", (SEED_ADMIN_EMAIL.lower(),))
    exists = cur.fetchone()
    if exists:
        return

    pw_hash = generate_password_hash(SEED_ADMIN_PASSWORD)
    conn.execute(
        """
        INSERT INTO users (name, email, phone, password_hash, role)
        VALUES (?, ?, ?, ?, 'admin');
        """,
        (
            "BiteRush Admin",
            SEED_ADMIN_EMAIL.lower(),
            "",
            pw_hash,
        ),
    )


def seed_foods(conn: sqlite3.Connection) -> None:
    foods = [
        # Starters (Veg)
        ("Paneer Tikka", "Smoky paneer cubes with capsicum, grilled to perfection.", 279, True, "Starters"),
        ("Veg Spring Rolls", "Crispy rolls stuffed with mixed vegetables.", 149, True, "Starters"),
        ("Hara Bhara Kabab", "Green herbs and peas, pan-fried with mint chutney.", 199, True, "Starters"),
        ("Aloo Tikki", "Golden potato patty with tangy sauces.", 129, True, "Starters"),
        ("Cheese Garlic Bread", "Buttery garlic bread topped with cheese.", 179, True, "Starters"),
        ("Stuffed Mushrooms", "Creamy herb-stuffed mushrooms, baked until golden.", 249, True, "Starters"),

        # Starters (Non-Veg)
        ("Chicken Tikka", "Char-grilled chicken tikka with onion rings.", 349, False, "Starters"),
        ("Chicken Spring Rolls", "Crispy chicken-filled spring rolls with sweet chili.", 219, False, "Starters"),
        ("Lollipop Chicken", "Tender chicken lollipops tossed in spicy glaze.", 399, False, "Starters"),
        ("Butter Garlic Prawns", "Prawns cooked in butter-garlic aroma.", 499, False, "Starters"),
        ("Fish Fry", "Crispy fried fish with lemon and pepper.", 349, False, "Starters"),
        ("Spicy Chicken Wings", "Hot wings with smoky seasoning.", 279, False, "Starters"),

        # Biryanis
        ("Veg Dum Biryani", "Basmati rice cooked dum style with mixed veg.", 329, True, "Biryanis"),
        ("Veg Handi Biryani", "Rich handi biryani with fragrant spices.", 359, True, "Biryanis"),
        ("Chicken Biryani", "Aromatic biryani with juicy chicken pieces.", 429, False, "Biryanis"),
        ("Mutton Biryani", "Slow-cooked mutton biryani with bold spices.", 599, False, "Biryanis"),
        ("Egg Biryani", "Biryani with boiled eggs and saffron essence.", 379, False, "Biryanis"),
        ("Paneer Biryani", "Creamy paneer cubes layered with biryani masala.", 409, True, "Biryanis"),

        # Curries (Veg)
        ("Paneer Butter Masala", "Soft paneer in silky butter tomato gravy.", 299, True, "Curries"),
        ("Kadai Paneer", "Paneer tossed in spicy kadai masala with capsicum.", 319, True, "Curries"),
        ("Veg Kolhapuri", "Spicy Maharashtrian veg curry with bhaji aroma.", 279, True, "Curries"),
        ("Chana Masala", "Chickpeas simmered in tangy onion-tomato masala.", 239, True, "Curries"),
        ("Rajma Masala", "Creamy kidney beans curry with spices.", 249, True, "Curries"),
        ("Aloo Matar", "Potato and peas curry with garam masala.", 219, True, "Curries"),
        ("Dal Makhani", "Creamy dal with butter and slow-cooked flavor.", 269, True, "Curries"),

        # Curries (Non-Veg)
        ("Chicken Butter Masala", "Chicken in rich buttery tomato gravy.", 399, False, "Curries"),
        ("Chicken Kadai", "Chicken cooked in kadai-style spices and capsicum.", 429, False, "Curries"),
        ("Egg Curry", "Spiced egg curry with thick gravy.", 319, False, "Curries"),
        ("Mutton Rogan Josh", "Classic Kashmiri-style mutton curry.", 649, False, "Curries"),
        ("Fish Curry", "Tangy fish curry with coastal spices.", 459, False, "Curries"),
        ("Prawn Masala", "Prawns cooked in thick masala gravy.", 549, False, "Curries"),

        # Indo-Chinese (Veg)
        ("Veg Manchurian", "Crispy veg balls in tangy manchurian sauce.", 259, True, "Indo-Chinese"),
        ("Chilli Garlic Veg Noodles", "Wok-tossed noodles with chilli garlic flavor.", 299, True, "Indo-Chinese"),
        ("Vegetable Fried Rice", "Classic fried rice with fresh veggies.", 279, True, "Indo-Chinese"),
        ("Schezwan Hakka Noodles", "Spicy hakka noodles with schezwan sauce.", 309, True, "Indo-Chinese"),
        ("Gobi 65", "Crispy cauliflower bites in spicy 65 masala.", 229, True, "Indo-Chinese"),
        ("Paneer Schezwan", "Spicy schezwan paneer tossed with veggies.", 349, True, "Indo-Chinese"),

        # Indo-Chinese (Non-Veg)
        ("Chicken Manchurian", "Chicken bites in thick manchurian gravy.", 379, False, "Indo-Chinese"),
        ("Chicken Hakka Noodles", "Wok-tossed noodles with chicken and veggies.", 399, False, "Indo-Chinese"),
        ("Chilli Chicken Fried Rice", "Spicy chilli chicken on fried rice.", 419, False, "Indo-Chinese"),
        ("Schezwan Chicken", "Schezwan style chicken with bell peppers.", 429, False, "Indo-Chinese"),
        ("Butter Chicken Noodles", "Buttery chicken sauce with noodles.", 459, False, "Indo-Chinese"),
        ("Egg Fried Rice", "Fluffy rice with egg and seasoning.", 299, False, "Indo-Chinese"),

        # Snacks / Rolls
        ("Veg Cheese Roll", "Spiced veggies and cheese in a soft roll.", 189, True, "Snacks & Rolls"),
        ("Veg Tandoori Roll", "Tandoori veg stuffing with mint mayo.", 209, True, "Snacks & Rolls"),
        ("Chicken Seekh Roll", "Seekh-style chicken in roll with onions.", 299, False, "Snacks & Rolls"),
        ("Chicken Tikka Roll", "Chicken tikka with sauces and crunchy veggies.", 319, False, "Snacks & Rolls"),
        ("Kathi Roll (Veg)", "Greens and paneer kathi roll with masala.", 219, True, "Snacks & Rolls"),
        ("Kathi Roll (Non-Veg)", "Chicken kathi roll with tangy spices.", 279, False, "Snacks & Rolls"),

        # Desserts
        ("Chocolate Lava Cake", "Warm chocolate center with vanilla ice cream.", 329, True, "Desserts"),
        ("Gulab Jamun (2 pcs)", "Soft gulab jamuns in aromatic syrup.", 199, True, "Desserts"),
        ("Rasmalai", "Creamy rasmalai with saffron notes.", 229, True, "Desserts"),
        ("Brownie with Ice Cream", "Fudgy brownie topped with ice cream.", 259, True, "Desserts"),
        ("Fruit Custard", "Chilled custard with fresh seasonal fruits.", 219, True, "Desserts"),

        # Beverages
        ("Masala Chai", "Classic chai with aromatic spices.", 69, True, "Beverages"),
        ("Cold Coffee", "Creamy cold coffee with chocolate drizzle.", 139, True, "Beverages"),
        ("Lemon Iced Tea", "Refreshing lemon tea with a cooling finish.", 119, True, "Beverages"),
        ("Mint Mojito", "Fresh mint and lime mocktail.", 129, True, "Beverages"),
        ("Fresh Lime Soda", "Tart lime soda, ultra refreshing.", 99, True, "Beverages"),
        ("Sparkling Berry Cooler", "Berry flavors with sparkling twist.", 159, True, "Beverages"),
    ]

    # Add more items so we cross 40 comfortably (both veg + non-veg).
    more_foods = [
        ("Veg Biryani Bowl", "Biryani bowl with raita and pickle.", 349, True, "Biryanis"),
        ("Chicken Dum Bowl", "Dum-style chicken bowl with raita.", 479, False, "Biryanis"),
        ("Paneer Tikka Masala", "Grilled paneer in spicy masala gravy.", 329, True, "Curries"),
        ("Chicken Tikka Masala", "Grilled chicken in creamy masala gravy.", 429, False, "Curries"),
        ("Sweet Corn Soup", "Creamy sweet corn soup with pepper.", 139, True, "Starters"),
        ("Tom Yum Soup (Chicken)", "Hot and sour Thai soup with chicken.", 229, False, "Starters"),
        ("Veg Fried Momos", "Pan-seared momos with spicy sauce.", 199, True, "Snacks & Rolls"),
        ("Chicken Momos", "Steamed chicken momos with chutney.", 239, False, "Snacks & Rolls"),
        ("Veg Manchow Soup", "Crispy chili-garlic manchow soup.", 149, True, "Starters"),
        ("Chicken Hot & Sour Soup", "Aromatic hot and sour chicken soup.", 189, False, "Starters"),
        ("Veg Pulao", "Comfort pulao with vegetables and spices.", 209, True, "Biryanis"),
        ("Egg Curry Bowl", "Egg curry bowl with rice-ready gravy.", 349, False, "Curries"),
        ("Mushroom Masala", "Mushrooms in bold masala gravy.", 289, True, "Curries"),
        ("Chicken Karahi", "Karahi style chicken with herbs and spices.", 509, False, "Curries"),
        ("Schezwan Veg Rice", "Schezwan spiced veg rice.", 289, True, "Indo-Chinese"),
        ("Schezwan Chicken Rice", "Schezwan spiced chicken rice.", 419, False, "Indo-Chinese"),
        ("Chilli Paneer", "Chilli paneer with bell peppers and sauce.", 359, True, "Indo-Chinese"),
        ("Chilli Chicken", "Spicy chilli chicken with crunchy peppers.", 449, False, "Indo-Chinese"),
        ("Garlic Butter Mushrooms", "Butter-garlic mushrooms, rich and savory.", 269, True, "Starters"),
        ("Butter Garlic Chicken", "Chicken cooked in garlic-butter aroma.", 459, False, "Starters"),
        ("Samosa (2 pcs)", "Crispy samosa with tangy filling.", 99, True, "Snacks & Rolls"),
        ("Chicken Popcorn", "Popcorn chicken with seasoning.", 249, False, "Snacks & Rolls"),
        ("Tandoori Roti with Gravy", "Roti with your choice of curry.", 249, True, "Curries"),
        ("Butter Roti with Chicken", "Roti with buttery chicken gravy.", 379, False, "Curries"),
        ("Classic Vanilla Sundae", "Vanilla sundae with toppings.", 199, True, "Desserts"),
        ("Chocolate Milkshake", "Thick chocolate milkshake.", 179, True, "Beverages"),
        ("Strawberry Smoothie", "Strawberry smoothie blended cold.", 189, True, "Beverages"),
        ("Iced Tea (Peach)", "Peach iced tea, sweet and refreshing.", 129, True, "Beverages"),
        ("Chicken Burger", "Juicy chicken burger with sauces.", 329, False, "Snacks & Rolls"),
        ("Veggie Burger", "Loaded veggie burger with crispy bite.", 279, True, "Snacks & Rolls"),
        ("Pasta Alfredo (Veg)", "Creamy alfredo pasta with herbs.", 299, True, "Desserts"),
        ("Pasta Alfredo (Chicken)", "Creamy alfredo pasta with chicken.", 399, False, "Desserts"),
        ("Paneer Wrap", "Paneer wrap with mayo and crunchy veggies.", 239, True, "Snacks & Rolls"),
        ("Chicken Wrap", "Chicken wrap with tangy sauce.", 299, False, "Snacks & Rolls"),
        ("Masala Coffee", "Coffee with Indian masala twist.", 99, True, "Beverages"),
        ("Green Punch", "A refreshing green cooler (mocktail).", 159, True, "Beverages"),
    ]

    foods.extend(more_foods)

    def image_for(name: str, is_veg: bool, category: str) -> str:
        """
        Deterministic mapping from food name/category to static image file.
        """
        name_l = (name or "").lower()
        prefix = "veg" if is_veg else "nonveg"

        # Desserts: map specific items (requested)
        if "gulab jamun" in name_l:
            return f"{prefix}-gulab-jamun.svg"
        if "rasmalai" in name_l:
            return f"{prefix}-rasmalai.svg"
        if "lava cake" in name_l:
            return f"{prefix}-chocolate-lava-cake.svg"
        if "brownie" in name_l:
            return f"{prefix}-brownie.svg"
        if "fruit custard" in name_l or "custard" in name_l:
            return f"{prefix}-fruit-custard.svg"

        # Category-based mapping
        category_map = {
            "Biryanis": f"{prefix}-biryani.svg",
            "Curries": f"{prefix}-curry.svg",
            "Indo-Chinese": f"{prefix}-indo-chinese.svg",
            "Starters": f"{prefix}-starters.svg",
            "Snacks & Rolls": f"{prefix}-snacks-rolls.svg",
            "Desserts": f"{prefix}-desserts.svg",
            "Beverages": f"{prefix}-beverages.svg",
        }
        if category in category_map:
            return category_map[category]

        return f"{prefix}-special.svg"

    # Insert new foods if the table is empty, otherwise only backfill missing images.
    cur = conn.execute("SELECT COUNT(*) AS cnt FROM foods;")
    foods_count = int(cur.fetchone()["cnt"])

    if foods_count == 0:
        for f in foods:
            img = image_for(f[0], bool(f[3]), f[4])
            conn.execute(
                """
                INSERT INTO foods (name, description, price, is_veg, category, is_available, image)
                VALUES (?, ?, ?, ?, ?, 1, ?);
                """,
                (f[0], f[1], f[2], 1 if f[3] else 0, f[4], img),
            )

    # Backfill image column for existing rows missing `image`.
    rows = conn.execute("SELECT id, name, is_veg, category, image FROM foods;").fetchall()
    for r in rows:
        if not r["image"]:
            img = image_for(r["name"], bool(r["is_veg"]), r["category"] or "")
            conn.execute("UPDATE foods SET image = ? WHERE id = ?;", (img, int(r["id"])))

