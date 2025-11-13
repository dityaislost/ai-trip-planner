import asyncio
import os
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from backend.data.cities import CITY_DATA

load_dotenv()
HF_TOKEN = os.getenv("HUGGINGFACE_API_KEY")

if HF_TOKEN:
    print("✅ Hugging Face token loaded successfully.")
else:
    print("⚠️ HUGGINGFACE_API_KEY not found in .env — using dynamic + mock data only.")


# Realistic flight generator (no external flight API required)
async def generate_flights(destination: str):
    destination = destination.lower()
    base_prices = {
        "jaipur": 3200,
        "goa": 7500,
        "mumbai": 6000,
        "kerala": 8000,
        "manali": 4500,
        "shimla": 4800,
        "delhi": 1500
    }
    base = base_prices.get(destination, 6000)
    common = [("IndiGo 6E-203", 500), ("Vistara UK-981", 700), ("Air India AI-489", 900)]
    flights = [{"option": name, "price": base + offset} for name, offset in common]
    return flights


# Hotel scraping (holidify fallback)
def scrape_hotels(destination: str):
    try:
        url = f"https://www.holidify.com/places/{destination.lower()}/hotels-where-to-stay.html"
        html = requests.get(url, timeout=8).text
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select(".hotelCardListing")[:8]
        hotels = []
        for card in cards:
            name = card.select_one(".hotelCardListing__hotelName")
            price = card.select_one(".price__value")
            if not name:
                continue
            hotels.append({
                "name": name.text.strip(),
                "price": int(price.text.replace(",", "")) if price else 3000,
                "rating": 4.0
            })
        if hotels:
            return hotels
    except Exception:
        pass
    return [
        {"name": "Heritage Stay", "price": 3500, "rating": 4.3},
        {"name": "Budget Inn", "price": 2500, "rating": 4.0},
    ]


# Activities scraping (Wikivoyage fallback)
def scrape_activities(destination: str):
    try:
        url = f"https://en.wikivoyage.org/wiki/{destination.capitalize()}"
        html = requests.get(url, timeout=8).text
        soup = BeautifulSoup(html, "html.parser")
        see = soup.find("span", id="See")
        if not see:
            return []
        ul = see.find_parent().find_next("ul")
        if not ul:
            return []
        acts = []
        for li in ul.find_all("li")[:10]:
            acts.append({"name": li.text.strip(), "price": 0, "type": "attraction"})
        if acts:
            return acts
    except Exception:
        pass
    return [
        {"name": "Local Sightseeing", "price": 0, "type": "general"},
        {"name": "Food Tour", "price": 800, "type": "food"},
    ]


async def research_agent(req):
    await asyncio.sleep(0.3)
    city = req.destination.lower()

    # First prefer the CITY_DATA mock if available
    if CITY_DATA.get(city):
        base = CITY_DATA[city]
        flights = base.get("flights", [])
        hotels = base.get("hotels", [])
        activities = base.get("activities", [])
    else:
        flights = await generate_flights(req.destination)
        hotels = scrape_hotels(req.destination)
        activities = scrape_activities(req.destination)

    # Optional HuggingFace enrichment
    if HF_TOKEN:
        try:
            headers = {"Authorization": f"Bearer {HF_TOKEN}"}
            prompt = (
                f"List 5 unique fun activities to do in {req.destination} "
                f"for someone interested in {', '.join(req.interests)}. "
                "Return only names, comma separated."
            )
            resp = requests.post(
                "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2",
                headers=headers,
                json={"inputs": prompt},
                timeout=12,
            )
            if resp.status_code == 200:
                data = resp.json()
                txt = None
                if isinstance(data, list) and len(data) and "generated_text" in data[0]:
                    txt = data[0]["generated_text"]
                elif isinstance(data, dict) and "generated_text" in data:
                    txt = data["generated_text"]
                if txt:
                    new = [
                        {"name": item.strip(), "price": 1000, "type": "general"}
                        for item in txt.replace("\n", ",").split(",") if len(item.strip()) > 2
                    ]
                    if new:
                        activities.extend(new)
                        print(f"✅ HuggingFace added {len(new)} new activities.")
            else:
                print(f"⚠️ HuggingFace API error: {resp.status_code}")
        except Exception as e:
            print("⚠️ HuggingFace enrichment failed:", e)

    return {"flights": flights, "hotels": hotels, "activities": activities}
