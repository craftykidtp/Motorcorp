# Motorcorp final handoff

## Start

Run `START_HERE.bat` from Windows. The bundled SQLite database is already migrated and populated. The script checks/creates the environment if needed, runs migrations and idempotent seed commands, checks Django and starts the local server.

## Accounts

- Admin: `admin` / the project-owner password already set in the included database.
- Customer: `rider.demo` / `MotorcorpRider@2026!`
- Workshop: `workshop.demo` / `MotorcorpWorkshop@2026!`

The customer and workshop accounts contain synthetic academic demonstration data. No real customers, bank transactions or manufacturer approvals are represented.

## Important URLs

- Public site: `http://127.0.0.1:8000/`
- Motorcycle catalogue: `/catalogue/`
- Engineering Lab: `/engineering/`
- Customer portal: `/my-motorcorp/`
- Workshop console: `/workshop/`
- Payment verification: `/workshop/payments/`
- Inventory: `/workshop/inventory/`
- Customisation requests: `/workshop/custom-requests/`
- Django administration: `/admin/`

## Database file

`db.sqlite3` is in the same folder as `manage.py`. It is SQLite, not MongoDB. Use DB Browser for SQLite to inspect it. The database includes migrations through `0013`, catalogue records and clearly labelled synthetic demo transactions.

## What is included

- Complete Django source and migrations.
- Populated SQLite database.
- Ten real local motorcycle WebP assets supplied for the project.
- Product photos and component SVG illustrations.
- Responsive Motorcorp public, customer and workshop templates.
- 2D interactive engineering blueprint explorer (no GLB dependency).
- Booking, service records, maintenance, inventory, feedback, customisation and manual UPI verification.
- ER diagram, relational schema, normalization notes, SQL demonstrations and DBMS report materials.

## Honest payment / engineering boundaries

The UPI integration records a reference and requires workshop staff to verify it against the actual statement. It is not an automatic bank webhook. The Engineering Lab is a 2D vector educational schematic, not rotatable 3D manufacturer CAD. The QR asset is a placeholder until a real QR is provided by the account holder.


## Final package contents

The submission archive includes a populated `db.sqlite3`, the Django source and migrations, seeded demonstration records, local motorcycle/product/component images, the 2D Engineering Lab, a Windows one-click launcher, a DB Browser helper, the DBMS report PDF, ERD, relational schema and SQL demonstration script.

No GLB/GLTF files or 3D runtime dependencies are included. The Engineering Lab uses a database-backed 2D vector assembly explorer.

To inspect the SQLite database, use DB Browser for SQLite. MongoDB Compass is not compatible with the `.sqlite3` file.

- `Motorcorp_SQL_Query_Results.pdf` and `DBMS_SQL_Query_Results.md` show result sets from the included SQLite database copy for the 15 SQL demonstrations.

The submitted archive includes the Windows virtual environment from the supplied project as a convenience. It was created against Python 3.13.9 at `C:\ProgramData\anaconda3`. The launcher checks whether it works; if not, it recreates `.venv` using an installed Python interpreter and installs the two pinned requirements.
