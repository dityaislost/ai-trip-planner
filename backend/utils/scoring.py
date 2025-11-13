from typing import List, Dict

def score_options(options: List[Dict], budget: int):
    if not options or budget <= 0:
        return []

    valid = [o for o in options if isinstance(o.get('price'), (int, float))]
    if not valid:
        return []

    avg_price = sum(o['price'] for o in valid) / len(valid)

    for o in valid:
        price = o.get('price', avg_price)
        rating = o.get('rating', 4.0)
        distance = o.get('distance_km', 0)

        price_score = max(0, 1 - abs(price - avg_price) / max(budget, 1))
        rating_bonus = 0.1 * (rating - 3)
        distance_penalty = min(0.2, distance / 20) if distance else 0

        o['score'] = round(price_score + rating_bonus - distance_penalty, 3)

    return sorted(valid, key=lambda x: x.get('score', 0), reverse=True)
