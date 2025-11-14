import asyncio
import os
from dotenv import load_dotenv
load_dotenv()

import google.generativeai as genai
from openai import OpenAI
from groq import Groq

from backend.agents.research_agent import research_agent
from backend.utils.scoring import score_options


OPENAI_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
GROQ_KEY = os.getenv("GROQ_API_KEY")

openai_client = None
gemini_client = None
groq_client = None

if OPENAI_KEY:
    try:
        openai_client = OpenAI(api_key=OPENAI_KEY)
        print("✅ OpenAI client initialized.")
    except Exception as e:
        print("⚠️ OpenAI initialization failed:", e)

if GEMINI_KEY:
    try:
        genai.configure(api_key=GEMINI_KEY)
        print("✅ Gemini client initialized.")
    except Exception as e:
        print("⚠️ Gemini initialization failed:", e)

if GROQ_KEY:
    try:
        groq_client = Groq(api_key=GROQ_KEY)
        print("🔥 Groq client initialized.")
    except Exception as e:
        print("⚠️ Groq initialization failed:", e)


async def optimizer_agent(data, req):
    await asyncio.sleep(0.1)

    flights = score_options(data.get("flights", []), req.budget)
    hotels = score_options(data.get("hotels", []), req.budget)
    activities = score_options(data.get("activities", []), req.budget)

    selected_flight = flights[0] if flights else None
    selected_hotel = hotels[0] if hotels else None
    selected_activities = activities[:3] if activities else []

    # Cost calculation using travellers & days
    estimated_total = 0

    # flight × travellers
    if selected_flight:
        estimated_total += selected_flight.get("price", 0) * req.travellers

    # hotel × travellers × days
    if selected_hotel:
        estimated_total += (
            selected_hotel.get("price", 0) * req.days * req.travellers
        )

    # activity × travellers
    if selected_activities:
        estimated_total += (
            sum(a.get("price", 0) for a in selected_activities)
            * req.travellers
        )

    return {
        "flight": selected_flight,
        "hotel": selected_hotel,
        "activities": selected_activities,
        "estimated_total": estimated_total,
    }


async def generator_agent(req, optimized_plan):
    await asyncio.sleep(0.2)

    prompt = (
        f"Create a detailed {req.days}-day travel itinerary for {req.travellers} travellers "
        f"going to {req.destination}. "
        f"Trip dates: {req.start_date} to {req.end_date}. only accept future travel dates. not past dates. "
        f"Total budget: ₹{req.budget}. "
        f"Interests: {', '.join(req.interests)}.\n\n"
        f"Use these selected flight, hotel, and activities: {optimized_plan}\n\n"
        "Include:\n"
        "- Day-by-day plan\n"
        "- Food suggestions\n"
        "- Best timings\n"
        "- Travel tips\n"
        "- Overall budget breakdown\n"
    )

   
    if groq_client:
        try:
            response = groq_client.chat.completions.create(
                model="llama3-8b-8192",
                messages=[
                    {"role": "system", "content": "You are an expert travel planner."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.8,
            )
            return response.choices[0].message["content"]
        except Exception as e:
            print("⚠️ Groq generation failed:", e)


    if openai_client:
        try:
            response = openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a friendly AI travel planner."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.8,
            )
            return response.choices[0].message.content
        except Exception as e:
            print("⚠️ OpenAI generation failed:", e)

 
    if GEMINI_KEY:
        try:
            model = genai.GenerativeModel("gemini-2.5-flash")
            result = model.generate_content(prompt)
            return result.text
        except Exception as e:
            print("⚠️ Gemini generation failed:", e)


    return (
        f"Trip to {req.destination} ({req.days} days, {req.travellers} travellers)\n"
        f"Dates: {req.start_date} → {req.end_date}\n"
        f"Estimated Cost: ₹{optimized_plan.get('estimated_total', 0)}\n\n"
        "Day 1: Arrival\n"
        "Day 2: Local sightseeing\n"
        "Day 3: Food & culture walk\n"
        "Day 4: Departure\n"
    )


async def orchestrate_trip_plan(req):
    research_data = await research_agent(req)
    optimized_plan = await optimizer_agent(research_data, req)
    itinerary = await generator_agent(req, optimized_plan)

    return {
        "agents": {
            "research": research_data,
            "optimizer": optimized_plan
        },
        "itinerary": itinerary
    }
