# Quick Start Guide

## Prerequisites
- Python 3.9+
- Node.js 18+ and npm/pnpm

## 5-Minute Setup

### 1. Backend Setup (2 minutes)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python seed_data.py  # Optional: seed demo data
uvicorn app.main:app --reload --port 8000
```

Backend will be running at: http://localhost:8000
API Docs: http://localhost:8000/docs

### 2. Frontend Setup (2 minutes)

```bash
cd frontend
npm install
npm run dev
```

Frontend will be running at: http://localhost:5173

### 3. Test the Application (1 minute)

1. Open http://localhost:5173 in your browser
2. Go to **Upload Logs** page
3. Upload the example CSV files from `backend/example_core_banking.csv` and `backend/example_gateway.csv`
4. Go to **Dashboard** and click **"Run Reconciliation"**
5. View results in **Mismatches** page

## Using Docker (Alternative)

```bash
docker-compose up --build
```

This starts both services automatically.

## What You'll See

- **Dashboard**: Summary cards, charts, and statistics
- **Upload Logs**: Upload CSV files from different systems
- **Mismatches**: Detailed view of all reconciliation mismatches

## Example CSV Format

```csv
txn_id,amount,timestamp,status
TXN001,1000.50,2024-01-15T10:30:00,SUCCESS
TXN002,500.25,2024-01-15T10:31:00,FAILED
```

## Troubleshooting

- **Backend won't start**: Check if port 8000 is available
- **Frontend won't start**: Check if port 5173 is available
- **CORS errors**: Ensure backend CORS_ORIGINS includes frontend URL
- **Database errors**: Delete `backend/recon_engine.db` and restart

For more details, see [README.md](README.md)

