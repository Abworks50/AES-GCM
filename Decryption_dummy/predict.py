import pandas as pd
import numpy as np
import pickle
import warnings
from sklearn.preprocessing import StandardScaler
from decrypt_utils import Decrypter


warnings.filterwarnings("ignore")

class Predictor:
    def __init__(self, feature_list):
        self.feature_list = feature_list
        self.labels = {
            1: ["Excellent!", "Refined, well-balanced, and high-quality wine."],
            2: ["Good" , "Enjoyable and balanced, suitable for most consumers."],
            3: ["Average", "Acceptable but may lack refinement."],
            4: ["Poor", "Low quality, likely undesirable."]
        }
    
    def predict(self):
        decrypt = Decrypter()
        model, scaler = decrypt.load_assets()

        scaled_features = scaler.transform([self.feature_list])
        prediction = model.predict(scaled_features)
        return prediction[0], self.labels[prediction[0]]