SMART TASK ANALYZER PROJECT

-------------------------------------

PROJECT DESCRIPTION
-------------------
Smart Task Analyzer is a task prioritization system that ranks tasks by urgency, importance, effort, and dependency impact using a scoring algorithm. The system helps users determine what to work on first instead of relying on manual judgment.

-------------------------------------

TECHNOLOGY STACK
----------------
Backend
- Python
- Django
- Django REST Framework
- SQLite

Frontend
- HTML
- CSS
- JavaScript

-------------------------------------

BACKEND SETUP
----------------
cd backend
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

-------------------------------------

FRONTEND SETUP
----------------
cd frontend
python -m http.server 5500

-------------------------------------

ACCESS URLS
----------------
Backend API server:
http://127.0.0.1:8000

Frontend UI:
http://localhost:5500/index.html

Admin panel:
http://127.0.0.1:8000/admin

-------------------------------------

RUN TESTS
----------------
cd backend
python manage.py test

-------------------------------------

SYSTEM ARCHITECTURE
-------------------
The system is divided into two parts:

Backend (Django API)
- Stores persistent task data
- Provides REST endpoints for task scoring
- Runs scoring algorithm

Frontend (Browser Interface)
- Collects input from user
- Sends JSON to backend
- Displays sorted results and explanations

-------------------------------------

API ENDPOINTS
-------------
POST /api/tasks/analyze/
- Accepts a list of tasks
- Returns tasks sorted by priority score
- Provides explanations for each score
- Does not store tasks

GET /api/tasks/suggest/
- Reads tasks from database
- Returns top 3 recommended tasks

-------------------------------------

SCORING LOGIC
-------------
Each task is evaluated using four factors:

Urgency
- Boosts near and overdue tasks

Importance
- Based on 1–10 user rating

Effort
- Prefers lower estimated hours

Dependencies
- Tasks blocking others rank higher

Strategies:
- Smart Balance: weights all factors
- Fastest Wins: favors low effort
- Deadline Driven: favors urgency
- High Impact: favors importance

-------------------------------------

CIRCULAR DEPENDENCY HANDLING
----------------------------
Circular dependencies are detected using dependency graph traversal.
Tasks in cycles are penalized and flagged in output explanations.

-------------------------------------

DATABASE
--------
SQLite is used for persistent storage.
Only the suggestion endpoint uses the database.
Analyze endpoint is stateless.

-------------------------------------

FRONTEND FEATURES
-----------------
- Add tasks using form
- Bulk input using JSON
- Strategy selection
- Visual priority indicators
- Explanation display
- Error handling

-------------------------------------

TESTING
-------
Unit tests validate:
- Overdue task handling
- Importance dominance
- Effort prioritization

-------------------------------------

SETUP BASIC STEPS
-----------------
1. Install Python
2. Create virtual environment
3. Install dependencies
4. Run migrations
5. Start Django server
6. Launch frontend using Python HTTP server

-------------------------------------

DESIGN DECISIONS
----------------
- Stateless scoring API
- Separate persistence and logic
- Lightweight frontend
- Manual strategy control
- Simple SQLite database