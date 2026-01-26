# React Frontend Setup Guide for Cricket API

This guide provides everything needed to build a frontend for the **Cricket Score Prediction API**.

## 1. Collaboration via GitHub
**Should you provide the code on GitHub?**
> [!IMPORTANT]
> **Yes.** Providing the backend code on GitHub (or a shared repo) is highly recommended.
- **Why?** It allows the frontend developer to see the exact API structure, run the backend locally if needed, and access the auto-generated documentation.
- **Auto-Docs**: FastAPI automatically generates an interactive documentation page at `http://your-server-url/docs`. Tell the developer to check this for real-time testing.

---

## 2. Running the Backend
To start the API server locally, the developer should run:

```bash
uvicorn main:app --reload
```

- **Port**: Usually runs on `http://localhost:8000`.
- **Note**: Ensure dependencies are installed first via `pip install -r requirements.txt`.

---

## 3. API JSON Input Schemas

The API has two main endpoints. Here are the exact JSON structures they expect.

### A. Prediction Endpoint (`/predict`)
**Purpose**: Predicts runs for the next 5 years based on current stats.

```json
{
  "Matches": 100,
  "Innings": 150,
  "Not_Outs": 20,
  "Batting_Average": 45.5,
  "High_Score": 183,
  "Strike_Rate": 85.0,
  "Run_Rate": 5.5,
  "Runs_per_Inning": 35.0,
  "NotOut_Ratio": 0.15,
  "Hundred_Rate": 0.05,
  "Fifty_Rate": 0.20,
  "Duck_Rate": 0.02,
  "Career_Length": 10,
  "Era": 2010,
  "Experience_Score": 75.0,
  "Career_Stage": 2
}
```

### B. Comparison Endpoint (`/compare`)
**Purpose**: Finds historically similar players based on style.

```json
{
  "Matches": 100,
  "Innings": 150,
  "Batting_Average": 45.5,
  "Strike_Rate": 85.0,
  "Run_Rate": 5.5,
  "Hundreds": 10,
  "Fifties": 25,
  "Ducks": 5,
  "Career_Length": 10
}
```

---

## 3. Frontend Setup Guide (React + Vite)

### Step 1: Initialize Project
Recommend using **Vite** for a fast, modern development experience.
```bash
# Create project
npm create vite@latest cricket-frontend -- --template react

# Install dependencies
cd cricket-frontend
npm install axios lucide-react
```

### Step 2: API Configuration
Create a helper file `src/api.js` to handle communication.

```javascript
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000'; // Update with your actual backend URL

export const predictScore = async (data) => {
  const response = await axios.post(`${API_BASE_URL}/predict`, data);
  return response.data;
};

export const comparePlayers = async (data) => {
  const response = await axios.post(`${API_BASE_URL}/compare`, data);
  return response.data;
};
```

### Step 3: Example Component (Predict)
A simple form logic for the predictor:

```jsx
import React, { useState } from 'react';
import { predictScore } from './api';

const Predictor = () => {
  const [formData, setFormData] = useState({
    Matches: 0,
    Innings: 0,
    // ... add other fields
  });
  const [result, setResult] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      const data = await predictScore(formData);
      setResult(data.predicted_next_5_year_runs);
    } catch (err) {
      console.error("Prediction failed", err);
    }
  };

  return (
    <div>
      <h2>Predict Future Runs</h2>
      <form onSubmit={handleSubmit}>
        {/* Simple Input Example */}
        <input 
          type="number" 
          placeholder="Matches" 
          onChange={(e) => setFormData({...formData, Matches: parseInt(e.target.value)})} 
        />
        {/* ... other inputs */}
        <button type="submit">Predict</button>
      </form>
      {result && <p>Predicted Runs: {result}</p>}
    </div>
  );
};

export default Predictor;
```

---

## 4. Troubleshooting
- **CORS Errors**: The backend is already configured with `allow_origins=["*"]`, so the frontend should connect without issues.
- **Port Conflict**: By default, FastAPI runs on `8000` and Vite on `5173`. Ensure both are running simultaneously.
