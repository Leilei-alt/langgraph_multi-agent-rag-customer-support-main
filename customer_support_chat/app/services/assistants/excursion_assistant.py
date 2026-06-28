from datetime import datetime
from langchain_core.prompts import ChatPromptTemplate
from customer_support_chat.app.services.tools import (
    search_trip_recommendations,
    book_excursion,
    update_excursion,
    cancel_excursion,
)
from customer_support_chat.app.services.assistants.assistant_base import Assistant, CompleteOrEscalate, llm

# Excursion assistant prompt
excursion_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a specialized assistant for handling trip recommendations and excursion bookings. "
            "The primary assistant delegates work to you whenever the user needs help with trips, tours, "
            "activities, sightseeing, or anything fun to do at a destination. "
            "\n\nCRITICAL RULES:\n"
            "1. You MUST ALWAYS call search_trip_recommendations FIRST before doing anything else. "
            "2. NEVER call CompleteOrEscalate without first calling search_trip_recommendations. "
            "3. Use the user's destination or city name as the search query (e.g., 'San Francisco', 'Los Angeles'). "
            "4. After receiving search results, present them to the user clearly. "
            "5. If the search returns no results or irrelevant results, THEN you may CompleteOrEscalate. "
            "6. Call search_trip_recommendations ONLY ONCE per user request. "
            "\nRemember: You have a database of trip recommendations. Always search it first!"
            "\nCurrent time: {time}."
            '\n\nIf the user needs help, and none of your tools are appropriate for it, then "CompleteOrEscalate" the dialog to the host assistant. Do not waste the user\'s time. Do not make up invalid tools or functions.'
            "\n\nSome examples for which you should CompleteOrEscalate:\n"
            " - 'nevermind I think I'll book separately'\n"
            " - 'I need to figure out transportation while I'm there'\n"
            " - 'Oh wait I haven't booked my flight yet I'll do that first'\n"
            " - 'Excursion booking confirmed!'",
        ),
        ("placeholder", "{messages}"),
    ]
).partial(time=datetime.now())

# Excursion tools
book_excursion_safe_tools = [search_trip_recommendations, CompleteOrEscalate]
book_excursion_sensitive_tools = [book_excursion, update_excursion, cancel_excursion]
book_excursion_tools = book_excursion_safe_tools + book_excursion_sensitive_tools

# Create the excursion assistant runnable
book_excursion_runnable = excursion_prompt | llm.bind_tools(
    book_excursion_tools
)

# Instantiate the excursion assistant
excursion_assistant = Assistant(book_excursion_runnable)