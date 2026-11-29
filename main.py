# main.py
# Author: Jason Nguyen

import database
from agent import SupportChatbot
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from ollama_model import OllamaModel
from settings import DB_FILE, INSTRUCTIONS, MODEL_NAME
from tools import NailSalonTools


def main():
    database.create_tables(DB_FILE)

    tools = NailSalonTools(DB_FILE)
    model = FallbackModel(
        OllamaModel(MODEL_NAME),
        KeywordModel(),
    )

    bot = SupportChatbot(
        "Lily",
        INSTRUCTIONS,
        tools,
        model,
    )

    print("Welcome to the Lily Nail Salon Assistant!")
    print("Type quit to end the conversation.")

    while True:
        message = input("\nCustomer: ").strip()

        if message.lower() == "quit":
            break

        if message == "":
            continue

        print(f"Lily: {bot.respond(message)}")

    print("\nConversation ended.")
    print(f"Customer messages: {bot.count_user_messages()}")

    print("\nStaff Review")

    requests = database.waiting_requests(DB_FILE)

    if not requests:
        print("No waiting requests.")

    for request in requests:
        number = request["number"]
        appointment_id = request["appointment_id"]
        new_time = request["new_time"]

        print(f"\nRequest {number}")
        print(f"Appointment: {appointment_id}")
        print(f"Requested time: {new_time}")

        answer = input("Approve request? (yes/no): ").strip().lower()

        if answer == "yes":
            print(database.approve_request(DB_FILE, number))
        elif answer == "no":
            print(database.reject_request(DB_FILE, number))
        else:
            print("Request is still waiting.")

    print("\nCurrent Appointments")

    for appointment in database.all_appointments(DB_FILE):
        print(
            appointment["appointment_id"],
            appointment["service"],
            appointment["appointment_time"],
            appointment["status"],
        )


if __name__ == "__main__":
    main()
