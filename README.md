---
title: Cricket Score Predictor
emoji: 🏏
colorFrom: green
colorTo: blue
sdk: docker
pinned: false
app_port: 7860
---

# Cricket Score Predictor API

This is a FastAPI-based API for predicting cricket scores and finding similar players based on historical data.

## Deployment

This API is ready to be deployed on Hugging Face Spaces using the Docker SDK.

## Endpoints

### 1. Root
- **Method**: `GET`
- **Path**: `/`
- **Description**: Returns a simple health check message.

### 2. Predict Score
- **Method**: `POST`
- **Path**: `/predict`
- **Description**: Predicts the next 5-year runs for a player based on their stats.

### 3. Compare Players
- **Method**: `POST`
- **Path**: `/compare`
- **Description**: Finds the most similar past players based on historical data.

## Local Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

## Frontend Integration

For details on how to connect a React frontend to this API, please refer to the [Frontend Setup Guide](./frontend_setup_guide.md).
