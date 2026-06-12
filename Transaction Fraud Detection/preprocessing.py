import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
import pickle

class DataPreprocessor:
    def __init__(self):
        self.label_encoder = LabelEncoder()
        self.scaler = StandardScaler()
        self.features = ['type','amount','oldbalanceOrg','newbalanceOrig','oldbalanceDest','newbalanceDest','balance_diff','error']
        
    def load_data(self, filepath):
        """Load the dataset"""
        df = pd.read_csv(filepath)
        return df
    
    def preprocess_data(self, df, training=True):
        """Preprocess the data"""
        # Create a copy to avoid modifying original data
        df_processed = df.copy()
        
        # Handle missing values
        df_processed = df_processed.fillna(0)
        
        # Feature Engineering
        # Calculate balance difference for origin account
        df_processed['balance_diff'] = df_processed['oldbalanceOrg'] - df_processed['newbalanceOrig']
        
        # Calculate error in transaction (amount should equal balance_diff for legitimate transactions)
        df_processed['error'] = abs(df_processed['amount'] - df_processed['balance_diff'])
        
        # Encode categorical variable 'type'
        if training:
            df_processed['type_encoded'] = self.label_encoder.fit_transform(df_processed['type'])
        else:
            df_processed['type_encoded'] = self.label_encoder.transform(df_processed['type'])
        
        # Select features for training/prediction
        X = df_processed[self.features].copy()
        X['type'] = df_processed['type_encoded']
        
        if training:
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            return X_scaled
        else:
            # Scale features using fitted scaler
            X_scaled = self.scaler.transform(X)
            return X_scaled
    
    def get_features_list(self):
        """Get the list of features used for training"""
        return self.features
    
    def save_preprocessors(self, label_encoder_path='label_encoder.pkl', scaler_path='scaler.pkl'):
        """Save the preprocessing objects"""
        with open(label_encoder_path, 'wb') as f:
            pickle.dump(self.label_encoder, f)
        with open(scaler_path, 'wb') as f:
            pickle.dump(self.scaler, f)
    
    def load_preprocessors(self, label_encoder_path='label_encoder.pkl', scaler_path='scaler.pkl'):
        """Load the preprocessing objects"""
        with open(label_encoder_path, 'rb') as f:
            self.label_encoder = pickle.load(f)
        with open(scaler_path, 'rb') as f:
            self.scaler = pickle.load(f)
