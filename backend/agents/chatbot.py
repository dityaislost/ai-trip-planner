import re
from backend.data.cities import CITY_DATA
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
client = None
if OPENAI_KEY:
    try:
        client = OpenAI(api_key=OPENAI_KEY)
    except Exception:
        client = None


def extract_city(message: str):
    msg = message.lower()
    for city in CITY_DATA.keys():
        if city in msg:
            return city
    return None


def format_city_info(city, data):
    flights = "\n".join([f"- {f['option']} (₹{f['price']})" for f in data.get('flights', [])])
    hotels = "\n".join([f"- {h['name']} (₹{h['price']}), rating {h.get('rating', 'N/A')}" for h in data.get('hotels', [])])
    activities = "\n".join([f"- {a['name']} ({a.get('type','')})" for a in data.get('activities', [])])

    return f"Travel Guide for {city.capitalize()}\n\nFlights:\n{flights}\n\nHotels:\n{hotels}\n\nActivities:\n{activities}"


async def chatbot_response(message: str):
    city = extract_city(message)
    if city and city in CITY_DATA:
        data = CITY_DATA[city]
        formatted = format_city_info(city, data)
        if client:
            try:
                result = client.chat.completions.create(
                    model="gpt-5-mini",
                    messages=[
                        {"role": "system", "content": "You are a travel chatbot. Format user queries nicely. You dont need to provide any other info expected travel,flights,hotel,stays and activities only and nothing else.if the user prompts anything expect the travel queries even its a general question you should respond with a polite message saying that you are a travel chatbot and can only help with travel related queries"},
                        {"role": "user", "content": f"Use this data to answer: {formatted}"}
                    ],
                )
                return result.choices[0].message.content
            except Exception:
                return formatted
        return formatted

    if client:
        try:
            result = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "system", "content": "You are a helpful travel assistant only give reponse to travel related queries and nothing else not even general queries"}, {"role": "user", "content": message}],
            )
            return result.choices[0].message.content
        except Exception:
            return "AI error occurred. Try again."

    return "No AI model configured."
