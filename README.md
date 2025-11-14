# ReconEngine - Real-Time Transaction Reconciliation Engine

A production-quality web application for reconciling transactions between multiple banking systems (Core Banking, Payment Gateway, etc.). Built for fintech hackathons and internal banking tools.

## Features

- **Transaction Ingestion**: Upload CSV files from different systems
- **Automated Reconciliation**: Compare transactions between systems to find:
  - Missing entries
  - Amount mismatches
  - Timestamp mismatches (with configurable tolerance)
  - Status mismatches
- **Dashboard**: Real-time statistics and visualizations
- **Mismatch Analysis**: Detailed view of all mismatches with filtering and search
- **Real-time Updates**: WebSocket support for live reconciliation updates
- **Heatmap Visualization**: Time-series analysis of mismatches

## Tech Stack

### Backend
- **Python 3** + **FastAPI**
- **SQLite** (easily switchable to PostgreSQL)
- **SQLAlchemy** ORM
- **Pydantic** for data validation
- **WebSocket** support for real-time updates

### Frontend
- **React** + **TypeScript**
- **Vite** for fast development
- **Tailwind CSS** for styling
- **Recharts** for data visualization
- **React Router** for navigation

## Project Structure

```
recon-engine/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routes
│   │   ├── core/         # Config, database
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic
│   │   └── websocket/    # WebSocket manager
│   ├── tests/            # Unit tests
│   ├── requirements.txt
│   └── seed_data.py      # Seed demo data
├── frontend/
│   ├── src/
│   │   ├── api/          # API client
│   │   ├── components/   # React components
│   │   └── routes/       # Page components
│   └── package.json
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.9+
- Node.js 18+ and npm/pnpm
- (Optional) Docker and Docker Compose

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. (Optional) Seed demo data:
```bash
python seed_data.py
```

5. Start the FastAPI server:
```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
# or
pnpm install
```

3. Start the development server:
```bash
npm run dev
# or
pnpm dev
```

The frontend will be available at `http://localhost:5173`

### Docker Setup (Optional)

1. From the project root, run:
```bash
docker-compose up --build
```

This will start both backend and frontend services.

## Usage

### 1. Upload Transaction Logs

1. Navigate to the **Upload Logs** page
2. Upload CSV files for Core Banking and Payment Gateway systems
3. CSV format:
```csv
txn_id,amount,timestamp,status
TXN001,1000.50,2024-01-15T10:30:00,SUCCESS
TXN002,500.25,2024-01-15T10:31:00,FAILED
```

**CSV Requirements:**
- Headers: `txn_id`, `amount`, `timestamp`, `status`
- Status values: `SUCCESS`, `FAILED`, `PENDING`
- Timestamp format: ISO 8601 (e.g., `2024-01-15T10:30:00` or `2024-01-15 10:30:00`)

### 2. Run Reconciliation

1. Go to the **Dashboard**
2. Click **"Run Reconciliation"** button
3. The system will compare transactions between CORE and GATEWAY systems
4. Results will appear in real-time via WebSocket updates

### 3. View Mismatches

1. Navigate to the **Mismatches** page
2. Select a reconciliation run from the dropdown
3. Filter by mismatch type or search by transaction ID
4. View detailed information about each mismatch

### 4. Monitor Dashboard

The dashboard shows:
- Summary cards with key metrics
- Line chart of mismatches over time
- Breakdown by mismatch type
- Heatmap visualization

## API Endpoints

### Ingestion
- `POST /api/ingest/{system_name}` - Upload CSV file

### Reconciliation
- `POST /api/reconcile` - Run reconciliation
- `GET /api/reconcile/{run_id}/mismatches` - Get mismatches for a run
- `GET /api/reconcile/runs` - Get all reconciliation runs

### Statistics
- `GET /api/stats/summary` - Get dashboard statistics

### WebSocket
- `WS /ws/mismatches` - Real-time mismatch updates

## Testing

### Backend Tests

Run unit tests:
```bash
cd backend
pytest tests/
```

Tests cover:
- Perfect match scenarios
- Missing transactions
- Amount mismatches
- Timestamp mismatches
- Status mismatches

## Configuration

### Backend

Edit `backend/app/core/config.py` or set environment variables:
- `DATABASE_URL`: Database connection string (default: SQLite)
- `CORS_ORIGINS`: Allowed CORS origins
- `DEFAULT_TIMESTAMP_TOLERANCE_SECONDS`: Default tolerance for timestamp comparison (default: 2)

### Frontend

Edit `frontend/src/api/client.ts` to change API base URL:
```typescript
const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
```

## Database

The application uses SQLite by default (stored in `backend/recon_engine.db`). To switch to PostgreSQL:

1. Update `DATABASE_URL` in `backend/app/core/config.py`:
```python
DATABASE_URL = "postgresql://user:password@localhost/recon_engine"
```

2. Install PostgreSQL adapter:
```bash
pip install psycopg2-binary
```

## Example CSV Files

### Core Banking (`core_banking.csv`)
```csv
txn_id,amount,timestamp,status
TXN001,1000.50,2024-01-15T10:30:00,SUCCESS
TXN002,500.25,2024-01-15T10:31:00,SUCCESS
TXN003,750.00,2024-01-15T10:32:00,SUCCESS
```

### Payment Gateway (`gateway.csv`)
```csv
txn_id,amount,timestamp,status
TXN001,1000.50,2024-01-15T10:30:00,SUCCESS
TXN002,500.30,2024-01-15T10:31:05,SUCCESS
TXN004,200.00,2024-01-15T10:33:00,SUCCESS
```

In this example:
- `TXN001`: Perfect match
- `TXN002`: Amount mismatch (500.25 vs 500.30) and timestamp mismatch (>2 seconds)
- `TXN003`: Missing in Gateway
- `TXN004`: Missing in Core Banking

## Development

### Backend Development
- Use `uvicorn app.main:app --reload` for auto-reload
- API docs available at `/docs` (Swagger UI)

### Frontend Development
- Vite provides hot module replacement
- TypeScript for type safety
- ESLint for code quality

## Production Deployment

1. Build frontend:
```bash
cd frontend
npm run build
```

2. Serve frontend static files (nginx, etc.) or use FastAPI static files

3. Use a production ASGI server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

4. Use PostgreSQL for production database

## License

This project is built for hackathon/demo purposes.

## Contributing

This is a hackathon project. Feel free to fork and extend!

