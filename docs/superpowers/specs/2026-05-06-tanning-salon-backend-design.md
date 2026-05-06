# Tanning Salon Backend Design Specification

## 1. Objective
Build a robust backend for a tanning salon that manages client bookings (online and walk-in), service availability, and pricing plans (packs and monthly subscriptions).

## 2. Background & Motivation
The salon offers two types of tanning (UV and Spray) and a stand-alone teeth whitening service. They need an automated system to track client credits and manage appointments across different equipment types.

## 3. Architecture & Tech Stack
- **Framework**: FastAPI (Python 3.10+)
- **Database**: SQLite (local storage)
- **ORM**: SQLAlchemy
- **Data Validation**: Pydantic

## 4. Data Model

### `Client`
- `id`: UUID (Primary Key)
- `name`: String
- `phone`: String (Unique)
- `email`: String (Optional)
- `created_at`: DateTime

### `Service`
- `id`: UUID (Primary Key)
- `name`: String (e.g., "UV Tanning", "Spray Tanning", "Teeth Whitening")
- `category`: Enum (TANNING_UV, TANNING_SPRAY, TEETH_WHITENING)
- `duration_minutes`: Integer
- `price_per_session`: Float

### `PricingPlan`
- `id`: UUID (Primary Key)
- `service_id`: UUID (Foreign Key to Service)
- `name`: String (e.g., "5 Pack", "10 Pack", "Monthly Unlimited")
- `credits`: Integer (Use -1 for unlimited)
- `price`: Float

### `CreditBalance`
- `id`: UUID (Primary Key)
- `client_id`: UUID (Foreign Key to Client)
- `service_id`: UUID (Foreign Key to Service)
- `balance`: Integer
- `is_monthly`: Boolean
- `expires_at`: DateTime (Optional)

### `Appointment`
- `id`: UUID (Primary Key)
- `client_id`: UUID (Foreign Key to Client)
- `service_id`: UUID (Foreign Key to Service)
- `start_time`: DateTime
- `end_time`: DateTime
- `status`: Enum (SCHEDULED, COMPLETED, CANCELLED, NO_SHOW)
- `is_walk_in`: Boolean

## 5. API Endpoints

### Clients
- `POST /clients/`: Create a new client (or get existing by phone).
- `GET /clients/{client_id}`: Retrieve client details.

### Services & Plans
- `GET /services/`: List all available services.
- `GET /plans/`: List all pricing plans.

### Credits
- `POST /clients/{client_id}/purchase`: Purchase a plan (adds credits to balance).
- `GET /clients/{client_id}/credits`: Check remaining credits.

### Appointments
- `GET /appointments/available`: Query available time slots for a specific service.
- `POST /appointments/`: Book an appointment (online or walk-in).
- `PATCH /appointments/{appointment_id}/status`: Update status (e.g., mark as Completed).
    - **Logic**: When status is updated to `COMPLETED`, automatically deduct 1 credit from the client's balance for that service (if not a monthly unlimited plan).

## 6. Business Rules
1. **Auto-Deduction**: Credits are only deducted upon completion of the service.
2. **Guest Booking**: Minimal info (name/phone) is required for booking; a client record is created/linked automatically.
3. **Availability**: No two appointments for the same `service_id` category can overlap (assuming 1 piece of equipment per category for now; can be extended with a `Resources` table later).
4. **Monthly Plans**: Monthly plans expire 30 days after purchase.

## 7. Verification & Testing
- **Unit Tests**: Test credit deduction logic and availability checks.
- **Integration Tests**: End-to-end flow from booking to completion.
- **Manual Verification**: Use FastAPI's Swagger UI (`/docs`) to verify endpoints.
