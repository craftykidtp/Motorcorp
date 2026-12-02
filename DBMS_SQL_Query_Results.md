# Motorcorp SQL query output evidence

The following outputs were executed against a temporary copy of the populated `db.sqlite3` using SQLite. They do not alter the included database. For DB Browser demonstration, open the included database and execute `DBMS_SQL_Demo.sql`.

## 1. SELECT: list all catalogue motorcycles.
Returned rows: **10**

| id | manufacturer | model_name | displacement_cc | category |
| --- | --- | --- | --- | --- |
| 10 | BMW | G 310 R | 313 | Naked |
| 6 | KTM | 390 Duke | 399 | Naked |
| 7 | KTM | RC 390 | 373 | Sport |
| 3 | Royal Enfield | Classic 350 | 349 | Roadster |
| 4 | Royal Enfield | Continental GT 650 | 648 | Cafe Racer |
| 5 | Royal Enfield | Himalayan 450 | 452 | Adventure |
| 9 | TVS | Apache RTR 310 | 312 | Naked |
| 2 | Triumph | Scrambler 400 X | 398 | Scrambler |
| 1 | Triumph | Speed 400 | 398 | Roadster |
| 8 | Yamaha | MT-15 | 155 | Naked |

## 2. WHERE: service appointments awaiting workshop action.
Returned rows: **2**

| id | motorcycle_id | requested_date | status | token_amount | quoted_total |
| --- | --- | --- | --- | --- | --- |
| 2 | 2 | 2026-11-30 | in_progress | 250 | 1200 |
| 1 | 1 | 2026-12-01 | requested | 550 | 2750 |

## 3. DISTINCT + ORDER BY: available motorcycle categories.
Returned rows: **6**

| category |
| --- |
| Adventure |
| Cafe Racer |
| Naked |
| Roadster |
| Scrambler |
| Sport |

## 4. Aggregate functions: model count and displacement range.
Returned rows: **1**

| model_count | smallest_cc | largest_cc | average_cc |
| --- | --- | --- | --- |
| 10 | 155 | 648 | 379.7 |

## 5. GROUP BY: number of catalogue models per category.
Returned rows: **6**

| category | models_in_category |
| --- | --- |
| Naked | 4 |
| Roadster | 2 |
| Sport | 1 |
| Scrambler | 1 |
| Cafe Racer | 1 |
| Adventure | 1 |

## 6. HAVING: categories containing at least two models.
Returned rows: **2**

| category | model_count |
| --- | --- |
| Naked | 4 |
| Roadster | 2 |

## 7. INNER JOIN: customer motorcycles with owner and catalogue details.
Returned rows: **2**

| registration_number | username | manufacturer | model_name | displacement_cc |
| --- | --- | --- | --- | --- |
| KA03MC2401 | rider.demo | Triumph | Speed 400 | 398 |
| KA05MC3502 | rider.demo | Royal Enfield | Classic 350 | 349 |

## 8. Three-table JOIN: model-specific service estimates and booking tokens.
Returned rows: **40**

| manufacturer | model_name | service_name | estimated_price | token_amount |
| --- | --- | --- | --- | --- |
| BMW | G 310 R | Periodic maintenance | 2500 | 500 |
| BMW | G 310 R | Engine oil & filter service | 1600 | 350 |
| BMW | G 310 R | Brake inspection & service | 1200 | 250 |
| BMW | G 310 R | Comprehensive inspection | 4200 | 800 |
| KTM | 390 Duke | Periodic maintenance | 2750 | 550 |
| KTM | 390 Duke | Engine oil & filter service | 1760 | 385 |
| KTM | 390 Duke | Brake inspection & service | 1320 | 275 |
| KTM | 390 Duke | Comprehensive inspection | 4620 | 880 |
| KTM | RC 390 | Periodic maintenance | 2750 | 550 |
| KTM | RC 390 | Engine oil & filter service | 1760 | 385 |

Showing the first 10 of {len(rows)} rows.

## 9. Three-table JOIN: appointment, customer's motorcycle and selected service.
Returned rows: **3**

| appointment_id | requested_date | status | registration_number | manufacturer | model_name | service_name | quoted_total | token_amount |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 3 | 2026-10-01 | completed | KA03MC2401 | Triumph | Speed 400 | Engine oil & filter service | 1760 | 385 |
| 2 | 2026-11-30 | in_progress | KA05MC3502 | Royal Enfield | Classic 350 | Brake inspection & service | 1200 | 250 |
| 1 | 2026-12-01 | requested | KA03MC2401 | Triumph | Speed 400 | Periodic maintenance | 2750 | 550 |

## 10. LEFT JOIN: customer motorcycles without a completed service record.
Returned rows: **1**

| id | registration_number | manufacturer | model_name |
| --- | --- | --- | --- |
| 2 | KA05MC3502 | Royal Enfield | Classic 350 |

## 11. Subquery: models with displacement above the catalogue average.
Returned rows: **5**

| manufacturer | model_name | displacement_cc |
| --- | --- | --- |
| Royal Enfield | Continental GT 650 | 648 |
| Royal Enfield | Himalayan 450 | 452 |
| KTM | 390 Duke | 399 |
| Triumph | Scrambler 400 X | 398 |
| Triumph | Speed 400 | 398 |

## 12. Payment status retrieval: submitted token payments and verification details.
Returned rows: **2**

| id | amount | upi_reference | status | submitted_at | username | appointment_id | registration_number |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | 250 | DEMO-NOT-A-REAL-UPI-REF-002 | verified | 2026-11-30 16:42:00.593335 | rider.demo | 2 | KA05MC3502 |
| 1 | 550 | DEMO-NOT-A-REAL-UPI-REF-001 | pending | 2026-11-30 16:42:00.589059 | rider.demo | 1 | KA03MC2401 |

## 13. INSERT: add one clearly labelled test spare part; safe to run repeatedly.
Returned rows: **1**

| id | name | category | unit_price | stock_quantity |
| --- | --- | --- | --- | --- |
| 10 | DBMS Demo Chain Lube | Test item | 1 | 1 |

## 14. UPDATE: modify the test spare record and verify the changed values.
Returned rows: **1**

| id | name | category | unit_price | stock_quantity |
| --- | --- | --- | --- | --- |
| 10 | DBMS Demo Chain Lube | Test item | 2 | 2 |

## 15. DELETE: remove the test record and verify that it is gone.
Returned rows: **0**

| id | name | category | unit_price | stock_quantity |
| --- | --- | --- | --- | --- |
