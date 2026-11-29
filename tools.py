# tools.py
# Author: Jason Nguyen

import database


class NailSalonTools:
    """Tools for the Lily Nail Salon Assistant."""

    def __init__(self, db_file):
        self.db_file = db_file

    def tool_list(self):
        """Return the tools available to the model."""
        return [
            self.check_service,
            self.look_up_appointment,
            self.request_appointment_change,
            self.check_request,
        ]

    def check_service(self, service):
        """Check the price and duration of a service.

        Args:
            service: The service name, like pedicure.
        """
        names = database.service_names(self.db_file)

        for name in sorted(names, key=len, reverse=True):
            if name in service.lower():
                result = database.find_service(self.db_file, name)
                price = result["price"]
                duration = result["duration_minutes"]

                return f"A {name} costs ${price:.2f} and takes {duration} minutes."

        return "That service was not found."

    def look_up_appointment(self, appointment_id):
        """Look up an appointment.

        Args:
            appointment_id: The appointment ID, like N100.
        """
        for word in appointment_id.upper().split():
            appointment = database.find_appointment(self.db_file, word.strip("?.!,#"))

            if appointment is not None:
                number = appointment["appointment_id"]
                service = appointment["service"]
                time = appointment["appointment_time"]
                status = appointment["status"]

                return (
                    f"Appointment {number} for a {service} "
                    f"is scheduled for {time} and is {status}."
                )

        return "No appointment with that ID was found."

    def request_appointment_change(self, appointment_id, new_time):
        """Request a new appointment time for staff approval.

        Args:
            appointment_id: The appointment ID, like N100.
            new_time: The requested date and time.
        """
        appointment_id = appointment_id.upper()

        if database.find_appointment(self.db_file, appointment_id) is None:
            return "No appointment with that ID was found."

        number = database.add_change_request(self.db_file, appointment_id, new_time)

        return (
            f"Request {number} was sent to staff. The appointment has not changed yet."
        )

    def check_request(self, number):
        """Check the status of an appointment change request.

        Args:
            number: The request number, like 1.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 1."
        except OverflowError:
            return f"There is no request {number}."

        if request is None:
            return f"There is no request {number}."

        appointment_id = request["appointment_id"]
        status = request["status"]

        if status == "waiting":
            return (
                f"Request {number} for appointment "
                f"{appointment_id} is waiting for staff."
            )

        return f"Request {number} for appointment {appointment_id} was {status}."

    def run(self, name, arguments, history):
        """Check tool requests before running them."""

        if name == "check_service":
            service = self.clean(arguments, "service")

            if service == "":
                return "The service is missing. Ask the customer."

            return self.check_service(service)

        if name == "look_up_appointment":
            appointment_id = self.clean(arguments, "appointment_id")

            if appointment_id == "":
                return "The appointment ID is missing."

            if not self.customer_said(history, appointment_id):
                return "The customer has not given that appointment ID."

            return self.look_up_appointment(appointment_id)

        if name == "request_appointment_change":
            appointment_id = self.clean(arguments, "appointment_id")
            new_time = self.clean(arguments, "new_time")

            if appointment_id == "" or new_time == "":
                return "The appointment ID and new time are both needed."

            if not self.customer_said(history, appointment_id):
                return "The customer has not given that appointment ID."

            if not self.customer_said(history, new_time):
                return "The customer has not given that new time."

            return self.request_appointment_change(appointment_id, new_time)

        if name == "check_request":
            number = self.clean(arguments, "number")

            if number == "":
                return "The request number is missing."

            if not self.customer_said(history, number):
                return "The customer has not given that request number."

            return self.check_request(number)

        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return an argument without extra spaces."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text as lowercase whole words."""
        cleaned = []

        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))

        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Check whether the customer provided the information."""
        wanted = self.words(text)

        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True

        return False
