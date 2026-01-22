import joblib
import json

f1 = joblib.load('feature_names.pkl')
f2 = joblib.load('knn_similarity_features.pkl')

print("FEATURES:", f1)
print("KNN_FEATURES:", f2)
