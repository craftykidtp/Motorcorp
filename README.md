# MOTORCORP
### Complete Django + SQLite Motorcycle Care and Customisation Platform

Motorcorp is an independent, multi-brand motorcycle care and customisation platform built with Django, SQLite, HTML, CSS and JavaScript. It combines a public editorial and showroom website, a customer ownership portal and a private workshop management console.

The project demonstrates the integration of web application development, relational database management, customer-facing services, workshop operations and interactive motorcycle visualisation.

---

## Quick Start (Windows)

1. Extract the `Motorcorp` project folder.
2. Double-click `START_HERE.bat`.
3. The launcher first validates the bundled Windows Python environment (Python 3.13.9 from the original project).
4. If the bundled environment cannot run on the current computer, the launcher creates a local `.venv` and installs the pinned dependencies from `requirements.txt`.
5. It applies database migrations, seeds the catalogue and synthetic demonstration records, performs project checks and starts the Django development server.
6. The browser opens at:

   `http://127.0.0.1:8000/`

Keep the terminal window open while using the application.

### Database Configuration

The populated `db.sqlite3` database is included in the project directory, alongside `manage.py`.

Django is already configured to use this database. No manual database creation or connection configuration is required.

The original `.venv` was created using Windows Python 3.13.9 at:

`C:\ProgramData\anaconda3`

The launcher validates the existing environment and falls back to creating a new environment if the original Python installation is unavailable.

---

## Access Accounts

Motorcorp includes three demonstration roles:

- **Administrator:** `admin`
- **Demo Customer:** `rider.demo`
- **Demo Workshop Staff:** `workshop.demo`

Demonstration credentials are provided separately for authorised academic evaluation.

Change all demonstration passwords before deployment. Never publish account credentials, Django `SECRET_KEY` values or `DEBUG=True` configurations in a public deployment.

---

## Application Areas

### 1. Public Website

Accessible without an account.

- Editorial and showroom homepage.
- Multi-brand motorcycle catalogue.
- Bundled local motorcycle photographs.
- Workshop service overview.
- Engineering Lab with an interactive 2D SVG exploded assembly explorer.
- Custom department colour and finish exploration.
- Motorcorp Journal.
- Interactive 3D Superbike Showcase.

### 2. Customer Portal

- Customer registration and login.
- Personal garage with registered motorcycles.
- Motorcycle maintenance status.
- Service history.
- Appointment requests.
- Model-specific illustrative service token prices.
- UPI reference submission.
- Payment verification status.
- Motorcycle customisation requests.
- Customer feedback.

### 3. Workshop and Administration

- Staff-only service queue.
- Appointment and service status updates.
- Service record creation.
- Payment verification queue.
- Inventory management.
- Customisation enquiry management.
- Django administration system.

---

## Engineering Lab

The Engineering Lab is a lightweight **2D SVG/vector assembly explorer**.

It does not require GLB files, Three.js, WebGL or 3D model downloads.

Features include:

- Selection of 13 motorcycle component records.
- Highlighting of the corresponding assembly group.
- Adjustable exploded separation slider.
- Reassembly of the schematic.
- Component label visibility controls.

Component names and descriptions are loaded from SQLite using the `MotorcycleComponent` and `MotorcycleModelComponent` database models.

The diagram is an educational generic assembly study. It is not manufacturer CAD data or a professional repair manual.

---

## 3D Superbike Showcase

Motorcorp also includes an interactive motorcycle showcase featuring GLB-format 3D motorcycle models.

The showcase provides browser-based 3D visualisation, allowing visitors to explore motorcycle models through interactive rendering.

### 3D Model Assets

The bundled GLB models are stored in:

`djangoapp/static/models/`

These assets are tracked using **Git Large File Storage (Git LFS)** to support motorcycle models that exceed GitHub's standard file-size limits.

### Retrieving the 3D Models

After cloning the repository, install Git LFS and retrieve the model assets:

```bash
git lfs install
git lfs pull
```

If Git LFS is not installed, the repository may contain pointer files instead of the actual 3D model assets.

The 3D Superbike Showcase and Engineering Lab are separate features:

- **3D Superbike Showcase:** Interactive GLB motorcycle visualisation.
- **Engineering Lab:** Lightweight 2D SVG-based component exploration.

---

## Database and DBMS

| Property | Implementation |
|---|---|
| Database engine | SQLite |
| Database file | `db.sqlite3` |
| Database access | Django ORM |
| Schema management | Django migrations |
| Migration range | `0001` through `0013` |
| SQL demonstration | `DBMS_SQL_Demo.sql` |
| ER diagram | `DBMS_ERD.png` |

### Database Contents

The included demonstration database contains:

- 10 motorcycle models.
- 13 motorcycle components.
- 130 model-component relationship records.
- 4 workshop services.
- 40 model/service price records.
- 9 spare parts.
- Synthetic customer and workshop transaction records.

### Database Documentation

The project includes the following database documentation:

- `DBMS_ERD.png` — Entity-Relationship Diagram.
- `DBMS_RELATIONAL_SCHEMA.md` — Relational schema and normalisation explanation.
- `DBMS_SQL_Demo.sql` — Executable SQL demonstrations.
- `DBMS_SQL_Query_Results.md` — SQL query results.
- `Motorcorp_SQL_Query_Results.pdf` — PDF presentation of SQL query results.
- `DBMS_DATABASE_GUIDE.md` — Instructions for inspecting the SQLite database.

### Inspecting the Database

Use **DB Browser for SQLite** to inspect `db.sqlite3`.

Within DB Browser, use:

- Database Structure — inspect tables, columns and relationships.
- Browse Data — view stored records.
- Execute SQL — execute SQL queries and demonstrations.

MongoDB Compass does not open SQLite database files.

Run destructive SQL examples against a copy of the database rather than the original project database.

---

## Image Assets

The project includes locally bundled visual assets.

### Motorcycle Photographs

Location:

`djangoapp/static/images/bikes/`

The ten bundled motorcycle photographs are mapped automatically to the `MotorcycleModel.image_url` field through the seed command.

They are used in the public motorcycle catalogue and customer garage.

### Product Photographs

Location:

`djangoapp/static/images/products/`

These images are used by the workshop inventory interface.

### Engineering Component Diagrams

Location:

`djangoapp/static/images/components/`

These assets support the Engineering Lab.

All files with a `.webp` extension have been normalised to actual WebP format to avoid incorrect image MIME types.

---

## Payment Demonstration Boundary

Motorcorp supports UPI reference submission and staff-side manual payment verification.

The QR graphic is a clearly labelled placeholder unless replaced by the account holder's actual QR code.

A static QR code cannot independently report payment success to Django.

A submitted UTR must be verified against the actual bank or UPI statement before staff mark a payment as verified.

Records prefixed with `DEMO` are synthetic and do not represent real payment evidence.

Service prices and maintenance values are illustrative academic data. Replace rates and maintenance intervals with workshop-approved and manufacturer-specific values before real-world use.

---

## Quality Checks and Verification

The packaged project has undergone the following checks:

- Django system check.
- Migration consistency verification.
- Execution of all 26 Django tests.
- Static image validation.
- SQLite database integrity checks.
- SQLite foreign-key checks.
- Execution of the SQL demonstration script against a copy of the populated database.

Refer to `VERIFICATION_STATUS.md` for exact verification results and known limitations.

The automated test suite verifies application behaviour separately from the static screenshots included in the report.

---

## Project Submission Files

The repository includes the following academic submission materials:

| File / Directory | Description |
|---|---|
| `Motorcorp_DBMS_Report.pdf` | Project overview, interface captures, ER diagram, table counts, normalisation, SQL coverage and verification summary. |
| `DBMS_ERD.png` | Relational Entity-Relationship Diagram. |
| `DBMS_RELATIONAL_SCHEMA.md` | Relational schema and 1NF, 2NF and 3NF explanation. |
| `DBMS_SQL_Demo.sql` | 15 executable SQL demonstrations. |
| `DBMS_SQL_Query_Results.md` | Actual SQLite query result sets. |
| `Motorcorp_SQL_Query_Results.pdf` | PDF presentation of SQL query results. |
| `DBMS_DATABASE_GUIDE.md` | Guide to inspecting the included SQLite database. |
| `VERIFICATION_STATUS.md` | Project verification results and limitations. |
| `docs/screenshots/` | Static captures rendered from Django page responses using the populated demonstration database. |

The PDF captures are static renderings of actual Django view responses. Interactive CRUD operations and role-protection behaviour are verified separately through the Django automated test suite.

Use the running local application for live interactions during academic evaluation.

---

## Important Security Notes

This project is intended as an academic demonstration and local development application.

Before deploying it publicly:

- Replace the development Django `SECRET_KEY`.
- Set `DEBUG=False`.
- Configure appropriate allowed hosts.
- Change all demonstration account passwords.
- Configure production-grade database and static-file handling.
- Use a secure payment verification process.
- Review environment variables and configuration files for exposed credentials.

Never commit private credentials, API keys, passwords or other sensitive configuration values to a public repository.

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django |
| Database | SQLite |
| Database access | Django ORM |
| Frontend | HTML5, CSS3, JavaScript |
| Engineering visualisation | SVG |
| 3D model format | GLB |
| 3D asset management | Git LFS |
| Version control | Git |
| Repository hosting | GitHub |

---

## Repository Setup

Clone the repository:

```bash
git clone https://github.com/craftykidtp/Motorcorp.git
```

Enter the project directory:

```bash
cd Motorcorp
```

Retrieve large 3D assets:

```bash
git lfs install
git lfs pull
```

For Windows, use the included launcher:

```text
START_HERE.bat
```

The launcher handles environment validation, dependency installation, migrations, demonstration data and server startup.

---

## Project Status

Motorcorp is an academic full-stack Django application demonstrating motorcycle catalogue management, customer ownership records, workshop operations, relational database integration and interactive motorcycle visualisation.

It combines a functional web application with supporting DBMS documentation, SQL demonstrations, an ER diagram, verification evidence and bundled visual assets.

**Developed as an academic project in Web Development and Database Management Systems.**