from typing import Any, Dict, Optional


def _is_keyword_present(name_l: str, keywords: list[str]) -> bool:
    return any(k in name_l for k in keywords)


def get_food_image_filename(food: Dict[str, Any]) -> str:
    """
    Picks a deterministic image filename from `static/img/` based on:
    - veg/non-veg
    - food name keywords (biryani, curry, noodles, desserts, etc.)
    - fallback to database category
    """
    name = (food.get("name") or "").strip()
    name_l = name.lower()

    is_veg_val = food.get("is_veg")
    is_veg = bool(is_veg_val)
    prefix = "veg" if is_veg else "nonveg"

    # 1) High-confidence name-based mapping (requested by user)
    if "biryani" in name_l:
        return f"{prefix}-biryani.svg"

    # Beverages (very common keywords)
    beverages_kw = [
        "chai",
        "coffee",
        "tea",
        "cold coffee",
        "iced tea",
        "lemon",
        "mojito",
        "soda",
        "lime",
        "mocktail",
        "cooler",
        "milkshake",
        "smoothie",
        "berry",
    ]
    if _is_keyword_present(name_l, beverages_kw):
        return f"{prefix}-beverages.svg"

    # Desserts
    desserts_kw = [
        "cake",
        "lava",
        "jamun",
        "rasmalai",
        "brownie",
        "custard",
        "sundae",
        "ice cream",
        "ice-cream",
        "vanilla",
    ]
    if _is_keyword_present(name_l, desserts_kw):
        return f"{prefix}-desserts.svg"

    # Indo-Chinese
    indochinese_kw = [
        "noodles",
        "hakka",
        "manchurian",
        "schezwan",
        "schezwan",
        "fried rice",
        "rice",
    ]
    # Note: `rice` is broad; we still prioritize here so items like "Schezwan Chicken Rice"
    # get the Indo-Chinese image. Biryani is already handled above.
    if _is_keyword_present(name_l, indochinese_kw) and (food.get("category") or "") == "Indo-Chinese":
        return f"{prefix}-indo-chinese.svg"
    if _is_keyword_present(name_l, ["noodles", "fried rice", "hakka", "schezwan", "manchurian"]):
        # If name strongly suggests Indo-Chinese, still map even if category is empty.
        return f"{prefix}-indo-chinese.svg"

    # Snacks & Rolls
    snacks_kw = [
        "roll",
        "wrap",
        "burger",
        "momos",
        "samosa",
        "popcorn",
    ]
    if _is_keyword_present(name_l, snacks_kw):
        return f"{prefix}-snacks-rolls.svg"

    # Curries / gravies
    curry_kw = [
        "curry",
        "masala",
        "kadai",
        "butter",
        "makhani",
        "rogan",
        "josh",
        "karahi",
        "handi",
        "dal",
        "rajma",
        "chana",
        "prawn",
        "fish curry",
    ]
    if _is_keyword_present(name_l, curry_kw):
        return f"{prefix}-curry.svg"

    # Starters / soups / grills
    starters_kw = [
        "tikka",
        "kebab",
        "kabab",
        "spring roll",
        "wings",
        "soup",
        "tandoori",
    ]
    if _is_keyword_present(name_l, starters_kw):
        return f"{prefix}-starters.svg"

    # 2) Fallback to DB category (deterministic, not random)
    cat = (food.get("category") or "").strip()
    category_map = {
        "Biryanis": f"{prefix}-biryani.svg",
        "Curries": f"{prefix}-curry.svg",
        "Indo-Chinese": f"{prefix}-indo-chinese.svg",
        "Starters": f"{prefix}-starters.svg",
        "Snacks & Rolls": f"{prefix}-snacks-rolls.svg",
        "Desserts": f"{prefix}-desserts.svg",
        "Beverages": f"{prefix}-beverages.svg",
    }
    if cat in category_map:
        return category_map[cat]

    # Final fallback (rare): still veg/nonveg deterministic.
    return f"{prefix}-special.svg"

