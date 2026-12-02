# Motorcorp relational schema and normalization notes

The Django-managed SQLite database is `db.sqlite3`. Names below are Django model names; SQLite tables are prefixed with `djangoapp_`.

## Core relations

| Relation | Primary key | Foreign keys / important attributes |
|---|---|---|
| UserProfile | id | `user_id` UNIQUE → auth_user; role; profile_image |
| MotorcycleModel | id | manufacturer, model_name, displacement_cc, category, catalogue_image; UNIQUE(manufacturer, model_name, displacement_cc) |
| MotorcycleComponent | id | slug UNIQUE, name, system, description, display_order |
| MotorcycleModelComponent | id | motorcycle_model_id → MotorcycleModel; component_id → MotorcycleComponent; UNIQUE(model, component) |
| CustomerMotorcycle | id | owner_id → auth_user; model_id → MotorcycleModel; registration_number UNIQUE; current_odometer CHECK >= 0 |
| WorkshopService | id | service_code UNIQUE; name; base_price CHECK >= 0; default_token_amount CHECK >= 0 and <= base_price; active flag |
| MotorcycleServicePricing | id | motorcycle_model_id → MotorcycleModel; service_id → WorkshopService; estimated_price CHECK >= 0; token_amount CHECK >= 0 and <= estimate; UNIQUE(model, service) |
| ServiceAppointment | id | motorcycle_id → CustomerMotorcycle; service_pricing_id → MotorcycleServicePricing nullable for legacy rows; requested_date; status; token_amount; quoted_total |
| ServiceRecord | id | motorcycle_id → CustomerMotorcycle; appointment_id UNIQUE nullable → ServiceAppointment; technician_id → auth_user; service_date; odometer_reading; oil and brake product fields; next-service values |
| MaintenanceItem | id | motorcycle_id → CustomerMotorcycle; component_id nullable → MotorcycleComponent; condition; last_replaced_on; next_due_odometer |
| SparePart | id | name UNIQUE; category; unit_price CHECK >= 0; stock_quantity |
| ServiceRecordPart | id | service_record_id → ServiceRecord; spare_part_id → SparePart; quantity; unit_price_at_service; UNIQUE(service_record, spare_part) |
| PaymentVerification | id | appointment_id → ServiceAppointment; customer_id → auth_user; verified_by_id nullable → auth_user; amount CHECK > 0; UPI reference UNIQUE; status; submitted/verified timestamps; one active pending/verified submission per appointment |
| CustomisationRequest | id | customer_id → auth_user; motorcycle_id nullable → CustomerMotorcycle; request type, paint finish, paint_hex, details, status |
| Feedback | id | motorcycle_id → CustomerMotorcycle; rating CHECK 1..5; message; created_at |

Legacy coursework tables `Student`, `Spare`, and `UploadedDocument` are retained for compatibility but are not part of the core Motorcorp business workflow. Django auth/admin/session/contenttypes tables are system tables and do not count toward application-table requirements.

## Relationship cardinalities

- User 1 — N CustomerMotorcycle.
- MotorcycleModel 1 — N CustomerMotorcycle.
- MotorcycleModel M — N MotorcycleComponent through MotorcycleModelComponent.
- MotorcycleModel M — N WorkshopService through MotorcycleServicePricing.
- CustomerMotorcycle 1 — N ServiceAppointment.
- CustomerMotorcycle 1 — N ServiceRecord.
- CustomerMotorcycle 1 — N MaintenanceItem.
- ServiceAppointment 1 — N PaymentVerification (rejected submissions can be retained; a conditional unique constraint permits only one active pending/verified submission at a time).
- ServiceRecord M — N SparePart through ServiceRecordPart.
- User 1 — N CustomisationRequest; CustomerMotorcycle 1 — N optional CustomisationRequest.
- CustomerMotorcycle 1 — N Feedback.

## Constraints and business rules

- Motorcycle registration number is unique.
- Catalogue manufacturer/model/displacement tuple is unique.
- Model/component and model/service pairings are unique.
- Payment UPI reference is unique and a payment amount must be positive. A conditional unique constraint allows only one pending/verified payment submission per appointment; rejected references remain in the audit history and allow a corrected resubmission.
- Component interval values are nullable; when supplied they must be positive.
- Odometer, spare-part prices and quote/token values cannot be negative.
- Booking token may not exceed the estimated service price.
- Service record part quantity must be positive; feedback rating is between 1 and 5.
- Form/view logic verifies a customer only books a motorcycle they own and selects a pricing row for that motorcycle model.
- The appointment stores quoted total and token amount as snapshots; future edits to the price matrix do not change historic bookings.

## Normalization examples

- **1NF:** values are atomic. For example, a service record stores a single `oil_brand_grade` value; multiple used parts are not packed into a comma-separated field but stored as rows in `ServiceRecordPart`.
- **2NF:** `MotorcycleModelComponent` and `MotorcycleServicePricing` resolve many-to-many associations. Attributes describing a component belong to `MotorcycleComponent`, while model-specific notes/intervals belong to the junction row; pricing values depend on the full (motorcycle model, service) pair.
- **3NF:** customer account details remain in `auth_user`/`UserProfile`; motorcycle model specifications remain in `MotorcycleModel`; workshop service definitions remain in `WorkshopService`; per-model prices remain in `MotorcycleServicePricing`. This avoids copying manufacturer/model and service descriptions into every appointment. Appointment amounts are intentionally stored as price snapshots because historical invoices/bookings must not change when future prices are revised.
