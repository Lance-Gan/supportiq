# SupportIQ

SupportIQ is an AI-powered support ticket intelligence platform.

## Current Features

- Create support tickets
- List support tickets
- Retrieve a ticket by ID
- Update ticket status
- Delete tickets
- MySQL persistence using Docker
- FastAPI interactive API documentation
- Bruno API collection
- Alembic database migrations
- Automatic rule-based ticket classification
- Automatic priority scoring
- Ticket pagination
- Status, category and priority filters
- Full-text-like title and description search
- Configurable sorting
- Reproducible sample ticket seed script

## Technology Stack

### Backend

- Python
- FastAPI
- SQLAlchemy
- PyMySQL
- Pydantic

### Database

- MySQL 8.4
- Docker Compose

### API Testing

- Bruno
- FastAPI Swagger

## Local Development

### Start MySQL

```bash
docker compose up -d mysql

Start the backend
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload

API documentation

Open:

http://127.0.0.1:8000/docs

## Database Migrations

Create a new migration:

```bash
cd backend
alembic revision --autogenerate -m "migration description"

Apply migrations:

alembic upgrade head

Show the current migration:

alembic current

Show migration history:

alembic history

##Add simulation data command:
```markdown
## Sample Data
Insert sample tickets:

```bash
cd backend
python -m scripts.seed_tickets

Replace existing tickets with sample data:

python -m scripts.seed_tickets --clear


alembic current
alembic history


uvicorn app.main:app --reload