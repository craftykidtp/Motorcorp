-- MOTORCORP DBMS SQL DEMONSTRATION (SQLite / DB Browser for SQLite)
-- Run SELECT/query statements first. The final INSERT/UPDATE/DELETE use a test spare record.
-- The INSERT is repeatable (upserts by unique name). Back up db.sqlite3 before destructive DML.

-- 1. SELECT: list all catalogue motorcycles.
SELECT id, manufacturer, model_name, displacement_cc, category
FROM djangoapp_motorcyclemodel
ORDER BY manufacturer, model_name;

-- 2. WHERE: service appointments awaiting workshop action.
SELECT id, motorcycle_id, requested_date, status, token_amount, quoted_total
FROM djangoapp_serviceappointment
WHERE status IN ('requested', 'confirmed', 'in_progress')
ORDER BY requested_date;

-- 3. DISTINCT + ORDER BY: available motorcycle categories.
SELECT DISTINCT category
FROM djangoapp_motorcyclemodel
ORDER BY category;

-- 4. Aggregate functions: model count and displacement range.
SELECT COUNT(*) AS model_count,
       MIN(displacement_cc) AS smallest_cc,
       MAX(displacement_cc) AS largest_cc,
       ROUND(AVG(displacement_cc), 1) AS average_cc
FROM djangoapp_motorcyclemodel;

-- 5. GROUP BY: number of catalogue models per category.
SELECT category, COUNT(*) AS models_in_category
FROM djangoapp_motorcyclemodel
GROUP BY category
ORDER BY models_in_category DESC;

-- 6. HAVING: categories containing at least two models.
SELECT category, COUNT(*) AS model_count
FROM djangoapp_motorcyclemodel
GROUP BY category
HAVING COUNT(*) >= 2
ORDER BY model_count DESC;

-- 7. INNER JOIN: customer motorcycles with owner and catalogue details.
SELECT cm.registration_number, u.username,
       mm.manufacturer, mm.model_name, mm.displacement_cc
FROM djangoapp_customermotorcycle cm
INNER JOIN auth_user u ON u.id = cm.owner_id
INNER JOIN djangoapp_motorcyclemodel mm ON mm.id = cm.model_id
ORDER BY u.username, cm.registration_number;

-- 8. Three-table JOIN: model-specific service estimates and booking tokens.
SELECT mm.manufacturer, mm.model_name, ws.name AS service_name,
       msp.estimated_price, msp.token_amount
FROM djangoapp_motorcycleservicepricing msp
INNER JOIN djangoapp_motorcyclemodel mm ON mm.id = msp.motorcycle_model_id
INNER JOIN djangoapp_workshopservice ws ON ws.id = msp.service_id
ORDER BY mm.manufacturer, mm.model_name, ws.display_order;

-- 9. Three-table JOIN: appointment, customer's motorcycle and selected service.
SELECT ap.id AS appointment_id, ap.requested_date, ap.status,
       cm.registration_number, mm.manufacturer, mm.model_name,
       ws.name AS service_name, ap.quoted_total, ap.token_amount
FROM djangoapp_serviceappointment ap
INNER JOIN djangoapp_customermotorcycle cm ON cm.id = ap.motorcycle_id
INNER JOIN djangoapp_motorcyclemodel mm ON mm.id = cm.model_id
LEFT JOIN djangoapp_motorcycleservicepricing msp ON msp.id = ap.service_pricing_id
LEFT JOIN djangoapp_workshopservice ws ON ws.id = msp.service_id
ORDER BY ap.created_at DESC;

-- 10. LEFT JOIN: customer motorcycles without a completed service record.
SELECT cm.id, cm.registration_number, mm.manufacturer, mm.model_name
FROM djangoapp_customermotorcycle cm
INNER JOIN djangoapp_motorcyclemodel mm ON mm.id = cm.model_id
LEFT JOIN djangoapp_servicerecord sr ON sr.motorcycle_id = cm.id
WHERE sr.id IS NULL
ORDER BY cm.registration_number;

-- 11. Subquery: models with displacement above the catalogue average.
SELECT manufacturer, model_name, displacement_cc
FROM djangoapp_motorcyclemodel
WHERE displacement_cc > (SELECT AVG(displacement_cc) FROM djangoapp_motorcyclemodel)
ORDER BY displacement_cc DESC;

-- 12. Payment status retrieval: submitted token payments and verification details.
SELECT pv.id, pv.amount, pv.upi_reference, pv.status, pv.submitted_at,
       u.username, ap.id AS appointment_id, cm.registration_number
FROM djangoapp_paymentverification pv
INNER JOIN auth_user u ON u.id = pv.customer_id
INNER JOIN djangoapp_serviceappointment ap ON ap.id = pv.appointment_id
INNER JOIN djangoapp_customermotorcycle cm ON cm.id = ap.motorcycle_id
ORDER BY pv.submitted_at DESC;

-- 13. INSERT: add one clearly labelled test spare part; safe to run repeatedly.
INSERT INTO djangoapp_sparepart (name, category, unit_price, stock_quantity)
VALUES ('DBMS Demo Chain Lube', 'Test item', 1.00, 1)
ON CONFLICT(name) DO UPDATE SET
    category = excluded.category,
    unit_price = excluded.unit_price,
    stock_quantity = excluded.stock_quantity;
SELECT * FROM djangoapp_sparepart WHERE name = 'DBMS Demo Chain Lube';

-- 14. UPDATE: modify the test spare record and verify the changed values.
UPDATE djangoapp_sparepart
SET unit_price = 2.00, stock_quantity = 2
WHERE name = 'DBMS Demo Chain Lube';
SELECT * FROM djangoapp_sparepart WHERE name = 'DBMS Demo Chain Lube';

-- 15. DELETE: remove the test record and verify that it is gone.
DELETE FROM djangoapp_sparepart
WHERE name = 'DBMS Demo Chain Lube';
SELECT * FROM djangoapp_sparepart WHERE name = 'DBMS Demo Chain Lube';
