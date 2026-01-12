# Application Plan: Kith (Clay.earth Clone)

## 1. Overview
Kith is a personal CRM application designed to help users deepen their relationships. Be thoughtful with the people who matter the most.
Inspired by [Clay.earth](https://clay.earth), Kith acts as a single source of truth for all personal and professional networks, offering automated enrichment, intelligent reminders, and a beautiful, privacy-focused interface.

## 2. Vision & Design
- **Aesthetics**: Premium, minimalist, and "alive".
    - **Themes**: System-aware Dark and Light modes.
    - **Visual Language**: High-quality typography (Inter/Geist), glassmorphism, subtle gradients, and fluid micro-animations.
    - **Inspiration**: Clay.earth, Apple.com, Spotify.
- **Platforms**: Web and Android (via PWA/TWA).
- **UX**: Fast, keyboard-centric navigation (Command K menu), seamless transitions between states.

## 3. Folder Structure
The project follows a monorepo-style structure:

```
/
├── docs/               # Project plans and specifications
├── wiki/               # User documentation
├── src/                # SvelteKit 2 Application (Frontend)
└── backend/            # Python 3.14 FastAPI Application & Database Migrations
```

## 4. Feature Specification

### 4.1. Core Features
- **Unified Contact View**:
    - Aggregated profile for each person.
    - Work history, education, social links.
    - Rich notes and interaction history.
- **Timeline (Chronology)**:
    - A linear feed of all interactions (meetings, emails, messages, notes).
    - "Moments" to capture quick thoughts.
- **Reconnection (Cadence)**:
    - Configurable reconnect cadences (e.g., "Catch up every 3 months").
    - Intelligent surfacing of people you haven't spoken to recently.
- **Search**:
    - Instant, fuzzy search across all contacts, notes, and fields.
    - Natural language queries (e.g., "Founders in New York").
- **Groups & Lists**:
    - Dynamic and static lists.
    - Tags for organizing networks.
- **Enrichment**:
    - Automated profile enhancement (pulling data from public sources - *Planned/Mocked for V1*).
- **Connection Graph**:
    - Interactive 2D/3D visualization of the network.
    - Visualize clusters and connections between contacts.
    - "Path to Person" (degrees of separation).

### 4.2. "Home" View
- **Review**: A daily stack of people to reconnect with or update.
- **Upcoming**: Birthdays, anniversaries, scheduled calls.
- **Recent**: People you've interacted with recently.

## 5. Technical Architecture

### 5.1. Application (`src/`)
- **Framework**: SvelteKit 2.
- **UI Library**: Svelte 5 (Runes).
- **Build Tool**: Vite.
- **Language**: TypeScript.
- **Styling**: Vanilla CSS with CSS Variables (Tokens) for theming.
    - *Goal*: Pixel-perfect implementation of the premium design.
- **Visualization**: `d3-force` or similar for the Connection Graph (Svelte optimized).

### 5.2. Backend & Database
- **Language**: Python 3.14.
- **Framework**: FastAPI.
- **Database**: PostgreSQL.
- **ORM**: SQLAlchemy / SQLModel.
- **Auth**: JWT / OAuth 2.0 with FastAPI Security.
- **API**: RESTful API + WebSockets for realtime updates.

### 5.3. Data Model (High Level)
- `profiles`: User data.
- `contacts`: People in the network.
- `interactions`: Event records.
- `reminders`: Scheduled tasks.
- `groups`: Organizational tags.

## 6. Implementation Stages

### Phase 1: Foundation
- [ ] Initialize SvelteKit 2 project (Svelte 5, TypeScript).
- [ ] Initialize Python 3.14 FastAPI backend.
- [ ] Set up PostgreSQL database and Alembic migrations.
- [ ] Implement Auth (FastAPI + JWT).

### Phase 2: Core Relationship Management
- [ ] Database Schema Design (SQLAlchemy/SQLModel).
- [ ] Contact CRUD (FastAPI Endpoints).
- [ ] Notes and Timeline (WebSockets).
- [ ] Basic Search.

### Phase 3: "Review" & Reconnect
- [ ] Implement Reconnect logic (Cadence).
- [ ] Build the "Home" Review UI (Tinder-style card stack or list).
- [ ] Notifications/Reminders.

### Phase 4: Polish & Enrichment
- [ ] Advanced UI/UX (Animations, Themes).
- [ ] Connect "Enrichment" services (or mock data).
- [ ] Wiki documentation.

## 7. Documentation (`wiki/`)
- User Guide: How to use the app.
- Developer Guide: Setup and Contribution.

## 8. Deployment and Infrastructure
- **Dockerized Stack**:
    - `docker-compose.yml` services:
        - `frontend`: Kith SvelteKit application.
        - `backend`: Python 3.14 FastAPI application.
        - `postgres`: PostgreSQL database.
    - `Dockerfile`: Multi-stage builds for frontend and backend.
- **Android Support**:
    - **PWA (Progressive Web App)** approach.
    - Manifest.json for installability on Android.
    - Service Workers for offline capabilities.
    - Responsive design targeting Android screen sizes.
