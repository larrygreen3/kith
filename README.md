# Kith - Personal CRM

Kith is a lightweight, self-hosted Personal CRM designed to help you deepen relationships with the people who matter most. It allows you to track interactions, manage contact details, and visualize your network.

## Features

- **Contact Management**: Store detailed profiles including company, job title, birthday, and custom preferences.
- **Interaction Timeline**: Log calls, meetings, and notes to keep a history of your relationship.
- **Relationship Mapping**: Define connections between contacts (e.g., "Colleague", "Spouse") to build a graph of your network.
- **Cadence Tracking**: Set reminder frequencies to ensure you stay in touch.
- **Attachments**: Upload and manage files related to contacts.

## Installation

Kith is designed to be deployed using Docker Compose.

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

### Quick Start

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/kith.git
    cd kith
    ```

2.  **Configure Environment**:
    Copy the example environment file:
    ```bash
    cp .env.example .env
    ```
    *Optional*: Edit `.env` to set your own database credentials or ports.

3.  **Run with Docker Compose**:
    ```bash
    docker compose up -d
    ```

4.  **Access the Application**:
    - Frontend: [http://localhost:5173](http://localhost:5173)
    - Backend API: [http://localhost:8000/docs](http://localhost:8000/docs)

5.  **Create First User**:
    - Navigate to the frontend.
    - Click **Register** to create your admin account.

## Documentation

Comprehensive documentation can be found in the `wiki/` directory:

- [Home](wiki/Home.md)
- [Getting Started](wiki/Getting-Started.md)
- [User Guide](wiki/User-Guide.md)
  - [Contacts](wiki/Contacts.md)
  - [Interactions](wiki/Interactions.md)
  - [Relationships](wiki/Relationships.md)

## Development

To run in development mode with hot-reloading:

1.  **Backend**:
    ```bash
    cd backend
    pip install -r requirements.txt
    uvicorn main:app --reload
    ```

2.  **Frontend**:
    ```bash
    cd src
    npm install
    npm run dev
    ```

## License

MIT

