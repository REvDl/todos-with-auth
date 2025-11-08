Todos with Auth (FastAPI Project)
Overview

This is a FastAPI project that implements a simple Todo application with authentication.
Users can register, log in, and manage their todos securely.

Features

JWT-based authentication

User registration and login

CRUD operations for todos

PostgreSQL database support (or any other supported by SQLAlchemy)

Configuration via .env for secure credentials

Installation

Clone the repository

git clone https://github.com/REvDl/todos-with-auth.git
cd todos-with-auth/Chat_gpt_SQL


Create and activate a virtual environment

python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux / MacOS
source .venv/bin/activate


Install dependencies

pip install -r requirements.txt

Environment Setup

Create a .env file in the project root:

DATABASE_URL=postgresql://username:password@localhost:5432/db_name
SECRET_KEY=your_secret_key_here
ACCESS_TOKEN_EXPIRE_MINUTES=30


DATABASE_URL – your database URL

SECRET_KEY – secret key for JWT encryption

ACCESS_TOKEN_EXPIRE_MINUTES – token expiration time in minutes

Important: Add .env to .gitignore so your credentials are not uploaded to GitHub.

Database Initialization

Create your database (PostgreSQL recommended).

Run the table initialization script:

python -m database.init_tables


The database tables will be created automatically.

Running the App
uvicorn main:app --reload


Open http://127.0.0.1:8000/docs in your browser to see the API documentation (Swagger UI).

API Endpoints
Authentication

POST /auth/register – register a new user

POST /auth/login – log in and get JWT token

Todos

GET /todos/ – list all todos

POST /todos/ – create a new todo

PUT /todos/{id} – update a todo

DELETE /todos/{id} – delete a todo

All /todos/ endpoints require a valid JWT token.

Contributing

Fork the repository

Create your branch (git checkout -b feature/YourFeature)

Commit your changes (git commit -m "Add some feature")

Push to the branch (git push origin feature/YourFeature)

Open a Pull Request

License

MIT License
