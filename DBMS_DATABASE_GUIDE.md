# Motorcorp DBMS database guide

## Database engine
Motorcorp uses **SQLite**, configured in `djangosite/settings.py`, with the database file `db.sqlite3` beside `manage.py`. Use **DB Browser for SQLite** to inspect this file. MongoDB Compass does not open SQLite files; it is for MongoDB databases.

## Included application records
The packaged database contains migrated tables and seeded catalogue records: 10 motorcycle models, 13 engineering components, 130 model-component mapping rows, 4 workshop services, 40 model/service price rows and 9 spare parts. It also contains clearly labelled synthetic demo customer, workshop, appointment, maintenance, history, customisation, feedback and payment-verification records.

## Credentials
- Administrator username: `admin` (password was set to the password supplied by the project owner during this conversation).
- Demo customer username: `rider.demo` / password: `MotorcorpRider@2026!`
- Demo workshop username: `workshop.demo` / password: `MotorcorpWorkshop@2026!`

Change these local demonstration passwords after evaluation. Never deploy this academic demo with its development secret key or sample credentials.

## Important evidence note
Records with `DEMO` in their description or UPI reference are synthetic. They exist to make joins, status retrieval and the staff dashboard demonstrable. They are not real customer transactions or actual bank confirmations.

## DB Browser steps
1. Open DB Browser for SQLite.
2. Select `db.sqlite3` in the same folder as `manage.py`.
3. Use Database Structure to show application tables and constraints.
4. Use Browse Data to inspect seeded records.
5. Use Execute SQL to run `DBMS_SQL_Demo.sql` statements.
6. For destructive SQL practice, use a copy of `db.sqlite3` first.

The website uses this file automatically; there is no manual database connection step. The included `OPEN_DATABASE.bat` opens the same database in DB Browser for SQLite when available.

If DB Browser for SQLite is not installed, obtain the official Windows build from https://sqlitebrowser.org/dl/. MongoDB Compass is not a substitute for this SQLite project.
