# AI-Based Human Attention Prediction System

A full-stack application that tracks user eye-gaze and head pose to predict attention levels based on context (e.g., reading, coding, meetings).

## Architecture overview
- **Frontend**: HTML5, CSS3, JavaScript. Captures webcam video, extracts frames, and sends them to the backend. Updates UI with real-time scores.
- **Backend**: Python (Flask). Receives images, processes them using OpenCV and MediaPipe to calculate head pose/attention, and logs data to PostgreSQL.
- **AI/ML**: MediaPipe (Face Mesh) for high-fidelity face and eye tracking, OpenCV for image processing and PnP (Perspective-n-Point) head pose estimation.
- **Database**: PostgreSQL with SQLAlchemy ORM.
- **Visualization**: Data from PostgreSQL can be exported or connected directly to Tableau / Power BI.

---

## Step-by-Step Guide

### Step 1: Prerequisites
Ensure you have the following installed:
- Python 3.8+
- PostgreSQL
- Node.js / Any simple HTTP server (for serving frontend)

### Step 2: Database Setup
1. Open your PostgreSQL terminal or pgAdmin.
2. Create a new database:
   ```sql
   CREATE DATABASE attention_db;
   ```
3. Update the `DATABASE_URL` in `backend/app.py` if your local postgres credentials differ from the default (`postgresql://user:password@localhost/attention_db`).
   Alternatively, set the environment variable:
   ```bash
   export DATABASE_URL="postgresql://your_user:your_password@localhost/attention_db"
   ```

### Step 3: Backend Setup
1. Navigate to the `backend` directory:
   ```bash
   cd backend
   ```
2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the Flask server:
   ```bash
   python app.py
   ```
   *The server will start on `http://localhost:5000` and automatically create the required database tables.*

### Step 4: Frontend Setup
1. Open a new terminal.
2. Navigate to the `frontend` directory:
   ```bash
   cd frontend
   ```
3. Serve the directory. You can use Python's built-in HTTP server:
   ```bash
   python -m http.server 8000
   ```
4. Open your browser and navigate to `http://localhost:8000`.

### Step 5: Usage
1. On the web interface, select your current context (e.g., "Reading" or "Coding").
2. Click **Start Tracking**. Allow the browser to access your webcam.
3. The system will capture a frame every second, send it to the Flask API, and display your attention score in real-time.
4. Click **Stop Tracking** when finished.

### Step 6: Data Visualization (Tableau / Power BI)
The system logs every attention score along with the timestamp and context into the `attention_logs` table in PostgreSQL.

**To connect to Tableau / Power BI:**
1. Open Tableau / Power BI.
2. Select **Get Data -> PostgreSQL**.
3. Enter your database credentials (Server: localhost, Database: attention_db, Port: 5432).
4. Load the `attention_logs` table.
5. **Create Visualizations:**
   - **Time-Series Line Chart**: Plot `Average Attention Score` over `Timestamp` to see attention decay or peaks over time.
   - **Bar Chart**: Plot `Average Attention Score` by `Context` to see which activities hold the most attention.
   - **Heatmaps**: Show time of day vs. attention score.