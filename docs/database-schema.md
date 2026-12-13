# Database schema

The schema is maintained in `backend/app/models` and initialized with `alembic upgrade head`. The baseline migration adopts an existing `users` table so it preserves current accounts.

## Relationships

```text
users 1 ─── * events       (events.created_by)
users 1 ─── * bookings     (bookings.user_id)
events 1 ─── * bookings    (bookings.event_id)
```

## Tables

### users

| Column | Type | Rules |
|---|---|---|
| id | integer | primary key |
| full_name | varchar(100) | required |
| email | varchar(255) | required, unique, indexed |
| hashed_password | varchar(255) | required; never returned by API |
| role | enum | database enum labels are `CUSTOMER` or `ADMIN`; the JSON API uses lowercase values |
| is_active | boolean | required, defaults true |
| created_at | timestamptz | required |

### events

| Column | Type | Rules |
|---|---|---|
| id | integer | primary key |
| title, description, venue, city | text/varchar | title, venue, city required |
| start_datetime, end_datetime | timestamptz | end follows start |
| booking_start_datetime, booking_end_datetime | timestamptz | booking end is no later than event start |
| ticket_price | numeric(10,2) | nonnegative |
| total_seats, available_seats | integer | total positive; availability is between zero and total |
| status | enum | database labels are `SCHEDULED`, `CANCELLED`, `COMPLETED`; API values are lowercase |
| created_by | integer | foreign key to users |
| created_at, updated_at | timestamptz | required |

### bookings

| Column | Type | Rules |
|---|---|---|
| id | integer | primary key |
| user_id, event_id | integer | foreign keys to users and events |
| quantity | integer | positive; API limits a request to ten tickets |
| total_price | numeric(12,2) | calculated from the stored event price |
| booking_reference | varchar(32) | unique |
| status | enum | database labels are `CONFIRMED` or `CANCELLED`; API values are lowercase |
| created_at | timestamptz | required |
| cancelled_at | timestamptz | set on cancellation |

Foreign keys restrict removal while bookings refer to an event or user. Event deletion is rejected when a confirmed booking exists. Events with historical cancelled bookings are marked cancelled so the ticket history remains valid.
