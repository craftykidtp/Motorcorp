# MOTORCORP - Complete Django + SQLite Project

Motorcorp is an independent, multi-brand motorcycle care and customisation platform built with Django, SQLite, HTML, CSS and JavaScript. It combines a public editorial/showroom website, customer ownership portal and private workshop console.

## Quick start (Windows)

1. Extract the `Motorcorp` folder.
2. Double-click `START_HERE.bat` - no manual database connection or code edits are required.
3. The launcher first validates the bundled Windows Python environment (Python 3.13.9 from the original project). If it cannot run on this computer, it creates a local `.venv` and installs the pinned packages from `requirements.txt`.
4. It applies migrations, seeds catalogue and synthetic demo records, checks the project and starts the Django server.
5. The browser opens at `http://127.0.0.1:8000/`. Keep the terminal window open while using the application.

The populated `db.sqlite3` is already in the same folder as `manage.py`. Django is configured to use it. You do not need to create a database or change connection settings. The included `.venv` was created with Windows Python 3.13.9 at `C:\ProgramData\anaconda3`; the launcher validates it and falls back to creating a new environment if that base installation is not present.

The SQLite database `db.sqlite3` is included, migrated and populated. The database file is beside `manage.py`.

## Access accounts

- Administrator: username `admin`; password is the password supplied by the project owner during setup.
- Demo customer: `rider.demo` / `MotorcorpRider@2026!`
- Demo workshop staff: `workshop.demo` / `MotorcorpWorkshop@2026!`

All three accounts are present in the included SQLite database. Change demonstration passwords after evaluation. Do not deploy this academic project publicly with its local `SECRET_KEY`, demonstration accounts or `DEBUG=True`.

## Application areas

### Public website (no account required)
- Editorial / showroom home page
- Motorcycle catalogue with bundled local photographs
- Workshop service overview
- Engineering Lab with an interactive 2D SVG exploded assembly explorer
- Custom department colour and finish exploration
- Motorcorp Journal

### Customer portal
- Customer registration and login
- Personal garage with registered motorcycles
- Maintenance status and service history
- Appointment requests and model-specific illustrative token prices
- UPI reference submission and verification status
- Customisation requests and feedback

### Workshop / administrator
- Staff-only service queue and appointment status updates
- Service record creation
- Payment verification queue
- Inventory management
- Customisation enquiry queue
- Django admin system administration

## Engineering Lab

The Engineering Lab is deliberately a lightweight **2D SVG/vector assembly explorer**. It does not require GLB files, Three.js, WebGL or 3D model downloads. Users can select one of 13 component records, highlight the corresponding assembly group, adjust the exploded separation slider, reassemble the schematic and toggle labels. The component names and descriptions are loaded from SQLite (`MotorcycleComponent` and `MotorcycleModelComponent`). The diagram is an educational generic study, not manufacturer CAD or a repair manual.

## Database / DBMS

- Engine: SQLite
- File: `db.sqlite3`
- ORM: Django ORM
- Schema management: migrations `djangoapp/migrations/0001` through `0013`
- Sample data: 10 motorcycle models, 13 components, 130 model-component rows, 4 workshop services, 40 model/service price rows, 9 spare parts and synthetic customer/workshop transactions.
- SQL evidence: `DBMS_SQL_Demo.sql`
- ER diagram: `DBMS_ERD.png` (also provided as SVG, DOT and Mermaid)
- Relational schema and normalization: `DBMS_RELATIONAL_SCHEMA.md`

Use **DB Browser for SQLite** to inspect `db.sqlite3`. MongoDB Compass does not open SQLite files. In DB Browser, use Database Structure, Browse Data and Execute SQL. Run destructive SQL examples against a copy of the database first.

## Image assets

The ten bundled motorcycle photographs are stored in `djangoapp/static/images/bikes/` and are mapped automatically to the `MotorcycleModel.image_url` field by the seed command. They render in the public catalogue and customer garage without manual uploads. Product photographs live in `djangoapp/static/images/products/` and are used by the workshop inventory table. Engineering component diagrams are in `djangoapp/static/images/components/`.

All files with a `.webp` extension have been normalised to actual WebP format to avoid incorrect image MIME types.

## Payment demonstration boundary

The project supports UPI reference submission and staff-side manual verification. The QR graphic is a clearly labelled placeholder unless replaced by the account holder's real QR. A static QR alone cannot report payment success back to Django. Verify a submitted UTR in the actual bank/UPI statement before marking payment verified. Records prefixed `DEMO` are synthetic and are not real payment evidence.

Service prices and maintenance values are illustrative academic data. Replace rates and intervals with workshop-approved / manufacturer-specific values before real-world use.

## Quality checks

The packaged project has been checked with Django `check`, migration consistency, all 26 Django tests, static image validation, SQLite integrity / foreign-key checks and execution of the SQL demo script against a copy of the populated database. See `VERIFICATION_STATUS.md` for exact results and limitations.


## Submission files

- `Motorcorp_DBMS_Report.pdf` - project overview, interface captures, ER diagram, table counts, normalization, SQL coverage and verification summary.
- `DBMS_ERD.png` - relational entity-relationship diagram.
- `DBMS_RELATIONAL_SCHEMA.md` - relational schema and 1NF/2NF/3NF explanation.
- `DBMS_SQL_Demo.sql` - 15 executable SQL demonstrations.
- `DBMS_SQL_Query_Results.md` and `Motorcorp_SQL_Query_Results.pdf` - actual SQLite result sets from a temporary copy of the included database.
- `DBMS_DATABASE_GUIDE.md` - how to inspect the included SQLite database.
- `docs/screenshots/` - static captures rendered from Django page responses using the populated demonstration database.
- `DEMO_ACCESS.txt` - local demonstration credentials.

The PDF captures are static renderings of actual Django view responses; interactive CRUD and role-protection behaviour is verified separately by the Django automated test suite. Use the running local site for live interactions during evaluation.
