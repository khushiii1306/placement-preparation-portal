# Placement Preparation Portal

A web-based placement preparation platform designed to help college students prepare for placement opportunities through practice modules, mock tests, and performance tracking.

## Overview

The Placement Preparation Portal provides separate interfaces for Students and Admins. Students can access preparation modules, attempt mock tests, view results, and track their preparation progress.

## Key Features

### Student Module
- Student Registration and Login
- Student Dashboard
- Aptitude Practice
- Coding Practice
- Mock Tests
- Test Results
- Performance and Progress Tracking

### Admin Module
- Separate Admin Interface
- Admin Dashboard

## Technology Stack

| Technology | Purpose |
|---|---|
| React.js | Frontend development |
| TypeScript | Type-safe frontend development |
| HTML5 | Web page structure |
| CSS3 | Styling and layouts |
| Python | Backend development |
| Flask | Backend API development |
| PostgreSQL | Database management |
| JWT | Token-based authentication |

## Project Architecture

The project follows a frontend-backend architecture.

- **Frontend:** React.js and TypeScript handle the user interface and user interactions.
- **Backend:** Python Flask is used to develop backend APIs and handle server-side requests.
- **Database:** PostgreSQL is used to store and manage application data.
- **Authentication:** JWT is used for token-based authentication.

## Getting Started

### Prerequisites

Make sure you have installed:

- Node.js and npm
- Python
- PostgreSQL
- Visual Studio Code

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

Navigate to the project folder:

```bash
cd Placement-Preparation-Portal
```

### 2. Frontend Setup

Open a terminal in VS Code and navigate to the frontend folder:

```bash
cd frontend
```

Install the dependencies:

```bash
npm install
```

Start the frontend development server:

```bash
npm run dev
```

### 3. Backend Setup

Open another terminal in VS Code and navigate to the backend folder:

```bash
cd backend
```

Activate the Python virtual environment (Windows PowerShell):

```powershell
.\venv\Scripts\Activate
```

Run the Flask backend:

```bash
flask --app app run
```

The backend server will be available at:

```text
http://127.0.0.1:5000
```

To stop the backend server, press `Ctrl + C` in the terminal.

## Project Objective

The main objective of this project is to provide students with a centralized platform for placement preparation, practice, mock assessments, and performance monitoring.

**Project Type:** College Minor Project  
**Domain:** Web Development
