# Softcom CCG Project

This project is a comprehensive management system built with Django, designed to handle assets, documents, maintenance, and human resources.

## Project Purpose

The main goal of this project is to provide a centralized platform for managing the lifecycle of assets, including their documentation, maintenance schedules, and personnel assignments.

## Features

*   **Asset Management:** Track assets, their locations, types, and statuses.
*   **Document Management:** Store and version documents related to assets, contracts, and more.
*   **Maintenance Planning:** Schedule and manage preventive and corrective maintenance tasks.
*   **Human Resources:** Manage employee information and their assignments to assets.

## Setup and Installation

### Prerequisites

*   Python 3.8+
*   Django 4.x
*   Django REST Framework

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd softcom_ccg_project
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: A `requirements.txt` file should be created for this step to work. This file is not currently present in the repository.)*

4.  **Set up the database:**
    ```bash
    python manage.py migrate
    ```

5.  **Create a superuser:**
    ```bash
    python manage.py createsuperuser
    ```

6.  **Run the development server:**
    ```bash
    python manage.py runserver
    ```

## Usage

Once the server is running, you can access the Django admin interface at `http://127.0.0.1:8000/admin/` to manage the system's data.

The project also exposes a set of REST APIs for interacting with the different modules. These can be explored using tools like Postman or by browsing the API endpoints directly if a browsable API is enabled.

## Project Structure

*   `assets/`: Manages physical assets and their properties.
*   `documents/`: Handles document storage, versioning, and categorization.
*   `maintenance/`: Contains models and logic for maintenance planning and work orders.
*   `rrhh/`: Manages employee data and their relationships with assets.
*   `softcom_ccg_project/`: The main Django project configuration.
*   `frontend/`: Contains the frontend application (if any).
