# Motorcorp

**An Integrated Digital Platform for Motorcycle Lifecycle Management, Maintenance and Customisation.**

Motorcorp is a Django-based web application designed to bring motorcycle ownership, maintenance management, workshop operations and customisation services into a unified digital platform.

The application provides separate customer and administrative workflows, enabling customers to manage their motorcycles, request services and monitor maintenance activities, while administrators oversee service operations and customer requests.

## Key Features

- **User Management:** Customer authentication and profile management.
- **Motorcycle Profiles:** Register and manage motorcycles associated with customer accounts.
- **Service Booking:** Request motorcycle maintenance and servicing.
- **Workshop Management:** Administrative management of service requests and service progress.
- **Maintenance Tracking:** Access motorcycle service history and maintenance-related information.
- **Customisation Requests:** Submit requests for motorcycle modifications and related services.
- **3D Superbike Showcase:** Interactive visualisation of motorcycle models using GLB assets and web-based 3D rendering.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Django |
| Database | SQLite |
| Frontend | HTML5, CSS3, JavaScript |
| 3D Visualisation | GLB, Google Model Viewer |
| Version Control | Git |
| Repository Hosting | GitHub |

## Project Structure

```text
Motorcorp/
├── manage.py
├── djangosite/
├── djangoapp/
│   ├── migrations/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   └── admin.py
├── requirements.txt
├── .gitignore
└── README.md
```

*The structure above is illustrative. Refer to the actual repository for the complete project layout.*

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/craftykidtp/Motorcorp.git
cd Motorcorp
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Apply database migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open the application at:

```text
http://127.0.0.1:8000/
```

## 3D Model Assets

The interactive motorcycle showcase uses GLB-format 3D assets. Due to their file sizes, these assets may be distributed separately through GitHub Releases rather than included in the main source repository.

Refer to the project's release assets and documentation for model availability and integration details.

## Version Control

Motorcorp uses Git for source-code version control and GitHub for repository hosting and project distribution.

## Project Information

**Project:** Motorcorp  
**Repository:** https://github.com/craftykidtp/Motorcorp  
**Version:** 1.0  
**Status:** Academic Full-Stack Development Project

## Licence

Refer to the repository's licence file for usage and distribution terms.
