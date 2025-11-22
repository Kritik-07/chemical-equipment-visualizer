# Chemical Equipment Parameter Visualizer

A hybrid application (Web + Desktop) for visualizing chemical equipment parameters.

## Features
- **Web App (React)**: Upload CSV, View Charts (Chart.js), History, PDF Report.

- **Desktop App (PyQt5)**: Upload CSV, View Charts (Matplotlib),History.

- **Backend (Django)**: Shared API for data processing and storage.

## Setup Instructions

### Prerequisites
- Python 3.8+
- Node.js 14+

### Backend Setup
1. Navigate to `backend/`:
   ```bash
   cd backend
   ```
2. Create and activate virtual environment:
   ```bash
   python -m venv venv
   # Windows -> powershell
   .\venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt 
   ```
   *(Note: If requirements.txt is missing, install: `django djangorestframework pandas matplotlib pyqt5 requests reportlab django-cors-headers`.)*
4. Run migrations:
   ```bash
   python manage.py migrate
   ```
5. Create superuser (for admin access):
   ```bash
   python manage.py createsuperuser
   ```
6. Start server:
   ```bash
   python manage.py runserver
   ```

### Web Frontend Setup
1. Navigate to `web-frontend/`:
   ```bash
   cd web-frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start dev server:
   ```bash
   npm run dev
   ```
4. Open browser at `http://localhost:5173`.

### Desktop App Setup
1. Ensure backend is running.

2. Navigate to `desktop-app/`:
   ```bash
   cd desktop-app
   ```
3. Install dependencies (if not already in backend venv, or use the same venv):
   ```bash
   pip install pyqt5 requests matplotlib
   ```
4. Run the app:
   ```bash
   python main.py
   ```

## Usage
1. **Login**: Use the credentials created in Backend Setup (superuser) or register (if implemented). Default admin: `admin` / `admin`.
2. **Upload**: Select `sample_equipment_data.csv`.
3. **Dashboard**: View statistics and charts.
4. **History**: View past uploads.
