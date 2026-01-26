from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel
import joblib
import pandas as pd
import numpy as np
from catboost import CatBoostRegressor

# ---------------------------
# Load model & features
# ---------------------------
model = CatBoostRegressor()
model.load_model("catboost_cricket_5y_model.cbm")
FEATURES = [
    'Matches', 'Innings', 'Not Outs',
    'Batting Average', 'High Score',
    'Strike_Rate', 'Run_Rate',
    'Runs_per_Inning', 'NotOut_Ratio',
    'Hundred_Rate', 'Fifty_Rate',
    'Duck_Rate', 'Career_Length',
    'Era',
    'Experience_Score',
    'Career_Stage'
]
# ---------------------------
# Load KNN similarity objects
# ---------------------------
knn_model = joblib.load("knn_player_similarity.pkl")
KNN_FEATURES = [
    'Matches', 'Innings', 'Batting Average',
    'Strike_Rate', 'Run_Rate',
    'Hundreds', 'Fifties', 'Ducks',
    'Career_Length'
]
knn_scaler = joblib.load("knn_similarity_scaler.pkl")
past_players_df = joblib.load("past_players_reference.pkl")

# Debug: Print available columns in past_players_df
print("Available columns in past_players_df:", past_players_df.columns.tolist())

app = FastAPI(
    title="Cricket Score Prediction API",
    version="1.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------
# Input Schema
# ---------------------------
class PlayerStats(BaseModel):
    Matches: int
    Innings: int
    Not_Outs: int
    Batting_Average: float
    High_Score: int
    Strike_Rate: float
    Run_Rate: float
    Runs_per_Inning: float
    NotOut_Ratio: float
    Hundred_Rate: float
    Fifty_Rate: float
    Duck_Rate: float
    Career_Length: int
    Era: int
    Experience_Score: float
    Career_Stage: int

class KNNPlayerStats(BaseModel):
    Matches: int
    Innings: int
    Batting_Average: float
    Strike_Rate: float
    Run_Rate: float
    Hundreds: int
    Fifties: int
    Ducks: int
    Career_Length: int

# ---------------------------
# Root
# ---------------------------
@app.get("/")
def home():
    return {"message": "Cricket Score Prediction API is running"}

# ---------------------------
# Prediction Endpoint
# ---------------------------
@app.post("/predict")
def predict_score(data: PlayerStats):
    
    input_dict = data.dict()
    
    # Convert field names to match FEATURES list
    input_dict_mapped = {
        'Matches': input_dict['Matches'],
        'Innings': input_dict['Innings'],
        'Not Outs': input_dict['Not_Outs'],
        'Batting Average': input_dict['Batting_Average'],
        'High Score': input_dict['High_Score'],
        'Strike_Rate': input_dict['Strike_Rate'],
        'Run_Rate': input_dict['Run_Rate'],
        'Runs_per_Inning': input_dict['Runs_per_Inning'],
        'NotOut_Ratio': input_dict['NotOut_Ratio'],
        'Hundred_Rate': input_dict['Hundred_Rate'],
        'Fifty_Rate': input_dict['Fifty_Rate'],
        'Duck_Rate': input_dict['Duck_Rate'],
        'Career_Length': input_dict['Career_Length'],
        'Era': input_dict['Era'],
        'Experience_Score': input_dict['Experience_Score'],
        'Career_Stage': input_dict['Career_Stage']
    }
    
    df = pd.DataFrame([input_dict_mapped])

    # Ensure correct column order
    df = df[FEATURES]

    # Replace inf just in case
    df = df.replace([np.inf, -np.inf], np.nan)

    # Predict (log scale)
    log_prediction = model.predict(df)[0]

    # Reverse log
    prediction = np.expm1(log_prediction)

    # Clean output (NO decimals, NO negatives)
    prediction = int(max(0, round(prediction)))

    return {
        "predicted_next_5_year_runs": prediction
    }

# ---------------------------
# Compare Players Endpoint
# ---------------------------
@app.post("/compare")
def compare_players(data: KNNPlayerStats):
    # Convert input to DataFrame
    input_dict = data.dict()
    
    # Create mapping dictionary
    knn_input_dict = {
        'Matches': input_dict['Matches'],
        'Innings': input_dict['Innings'],
        'Batting Average': input_dict['Batting_Average'],
        'Strike_Rate': input_dict['Strike_Rate'],
        'Run_Rate': input_dict['Run_Rate'],
        'Hundreds': input_dict['Hundreds'],
        'Fifties': input_dict['Fifties'],
        'Ducks': input_dict['Ducks'],
        'Career_Length': input_dict['Career_Length']
    }
    
    knn_input_df = pd.DataFrame([knn_input_dict])
    
    # Ensure column order matches KNN_FEATURES
    knn_input_df = knn_input_df[KNN_FEATURES]

    # Replace inf → nan
    knn_input_df = knn_input_df.replace([np.inf, -np.inf], np.nan)

    # Scale input
    input_scaled = knn_scaler.transform(knn_input_df)

    # Find neighbors
    distances, indices = knn_model.kneighbors(input_scaled)

    results = []
    
    # Check which columns are available in past_players_df
    available_columns = past_players_df.columns.tolist()
    
    for dist, idx in zip(distances[0], indices[0]):
        # Get player info
        player_info = past_players_df.iloc[idx]
        
        # Try different possible column names for player name
        player_name_key = None
        possible_name_keys = ['Player Name', 'player_name', 'name', 'Player', 'player']
        for key in possible_name_keys:
            if key in available_columns:
                player_name_key = key
                break
        
        if player_name_key is None:
            player_name = f"Player_{idx}"
        else:
            player_name = str(player_info[player_name_key])
        
        # Try different possible column names for runs
        runs_key = None
        possible_runs_keys = ['Runs', 'runs', 'total_runs', 'career_runs', 'Runs_Scored']
        for key in possible_runs_keys:
            if key in available_columns:
                runs_key = key
                break
        
        if runs_key is None:
            # If no runs column found, try to calculate from other columns
            try:
                # Try to estimate runs from batting average and innings if available
                if 'Batting_Average' in available_columns and 'Innings' in available_columns:
                    runs = int(player_info['Batting_Average'] * player_info['Innings'])
                else:
                    runs = 0
            except:
                runs = 0
        else:
            try:
                runs = int(player_info[runs_key])
            except:
                runs = 0
        
        results.append({
            "player_name": player_name,
            "career_runs": runs,
            "similarity_distance": round(float(dist), 3)
        })

    return {
        "most_similar_players": results,
        "available_columns_in_data": available_columns  # For debugging
    }