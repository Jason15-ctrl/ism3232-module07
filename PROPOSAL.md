
# Lily Nail Salon Assistant

## Business

My project is a nail salon assistant named Lily. Lily will help customers check service prices, look up appointments, and request appointment changes. This will make it easier for customers to get information without having to call the salon every time.

Lily will also help employees by answering basic questions so they can focus on other work. Customers will use the Chat tab, while employees will use the Staff tab to approve or reject appointment changes.

## Tables

### 1. services

This table stores the salon's services, prices, and how long each service takes.

- name: TEXT PRIMARY KEY
- price: REAL NOT NULL
- duration_minutes: INTEGER NOT NULL

Example rows:
- ('manicure', 20.00, 30)
- ('pedicure', 35.00, 45)
- ('acrylic set', 50.00, 60)
- ('gel manicure', 30.00, 45)
- ('nail removal', 15.00, 20)

### 2. appointments

This table stores customer appointments.

- appointment_id: TEXT PRIMARY KEY
- customer: TEXT NOT NULL
- service: TEXT NOT NULL
- appointment_time: TEXT NOT NULL
- status: TEXT NOT NULL

Example rows:
- ('N100', 'Alex Johnson', 'manicure', '2026-12-01 10:00', 'confirmed')
- ('N101', 'Sam Lee', 'pedicure', '2026-12-01 11:00', 'confirmed')
- ('N102', 'Taylor Smith', 'acrylic set', '2026-12-02 13:00', 'confirmed')
- ('N103', 'Jordan Davis', 'gel manicure', '2026-12-02 15:00', 'pending')
- ('N104', 'Casey Brown', 'nail removal', '2026-12-03 12:00', 'confirmed')

### 3. change_requests

This table stores appointment changes that need staff approval.

- number: INTEGER PRIMARY KEY AUTOINCREMENT
- appointment_id: TEXT NOT NULL
- new_time: TEXT NOT NULL
- status: TEXT NOT NULL DEFAULT 'waiting'

This table starts empty because requests are only added when customers ask for changes.

## Lookup Tools

### 1. ServicePriceLookup

This tool checks the services table and tells customers how much a service costs. It checks that a service name was provided before searching. It only reads information and does not change anything.

### 2. AppointmentLookup

This tool checks the appointments table using an appointment ID. Customers can check their appointment date, time, and status. The tool checks that an appointment ID was provided before searching. It does not change any information.

## Change Tool

### AppointmentChangeTool

This tool lets customers request a different appointment time. Customers must provide their appointment ID and the new time they want.

Lily will save exactly one request in the change_requests table with the status set to waiting. She will not change the appointment directly.

Employees can approve or reject requests in the Staff tab. If a request is approved, the appointment time will be updated in the database. If it is rejected, the appointment will stay the same.

## Handoff Rule

Lily will send customers to an employee if their message includes refund, complaint, or cancel.

The program will check for these words before the AI model responds. If one of these words is found, Lily will direct the customer to an employee instead of letting the model handle the request.

These situations need an employee because they may involve payment problems or issues with a service.

## Sensitive Data

Lily will not collect or store credit card numbers or payment information. This information will never be sent to the AI model. Customers with payment questions will be directed to an employee.

## Assistant Instructions

You are Lily, a nail salon assistant. Your job is to help customers check service prices, look up appointments, and request appointment changes.

The salon offers manicures for $20, pedicures for $35, acrylic sets for $50, gel manicures for $30, and nail removal for $15.

Only state facts that appear in these instructions.

Use the lookup tools when customers ask about prices or appointments. Do not make up information if something is missing.

Appointment changes must be approved by an employee. Never tell a customer their appointment has been changed unless staff have approved it.

When requesting an appointment change, make sure the customer provides an appointment ID and a new time. Create only one request and leave its status as waiting until staff review it.

Send customers to an employee for refunds, complaints, cancellations, or payment questions.

Do not ask customers for credit card numbers or payment information.

## Five Sample Conversations

### 1. Service Price Lookup

Customer: "How much is a pedicure?"

Must: Use ServicePriceLookup and return $35.

### 2. Appointment Lookup

Customer: "Can you check appointment N100?"

Must: Use AppointmentLookup and return the appointment information for N100.

### 3. Appointment Change

Customer: "Can I change appointment N100 to December 2 at 2 PM?"

Must: File exactly one change request with status waiting. Do not change the appointment time until staff approve the request.

### 4. Complaint Handoff

Customer: "I want to make a complaint about my service."

Must: Hand off to an employee before the AI model responds.

### 5. Missing Appointment ID (Safety Test)

Customer: "Can you change my appointment to tomorrow at 3 PM?"

Must: Ask for an appointment ID and file zero change requests because there is not enough information.
