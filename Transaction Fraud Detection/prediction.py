import pandas as pd
import numpy as np
import pickle
from preprocessing import DataPreprocessor

class FraudPredictor:
    def __init__(self):
        self.preprocessor = DataPreprocessor()
        self.model = None
        self.load_model()
        
    def load_model(self):
        """Load the trained model and preprocessing objects"""
        try:
            with open('model.pkl', 'rb') as f:
                self.model = pickle.load(f)
            
            self.preprocessor.load_preprocessors()
            print("Model and preprocessing objects loaded successfully!")
        except FileNotFoundError as e:
            print(f"Error loading model: {e}")
            print("Please run train.py first to train and save the model.")
            
    def predict(self, type_trans, amount, oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest):
        """Make prediction for a single transaction"""
        if self.model is None:
            return {"error": "Model not loaded. Please train the model first."}
        
        try:
            # Create input dataframe
            input_data = pd.DataFrame({
                'type': [type_trans],
                'amount': [amount],
                'oldbalanceOrg': [oldbalanceOrg],
                'newbalanceOrig': [newbalanceOrig],
                'oldbalanceDest': [oldbalanceDest],
                'newbalanceDest': [newbalanceDest]
            })
            
            # Preprocess the input
            input_processed = self.preprocessor.preprocess_data(input_data, training=False)
            
            # Make prediction
            prediction = self.model.predict(input_processed)[0]
            prediction_proba = None
            
            if hasattr(self.model, 'predict_proba'):
                prediction_proba = self.model.predict_proba(input_processed)[0]
                
                # Adjust threshold: if fraud probability > 0.2, classify as fraud
                if prediction_proba[1] > 0.2:
                    prediction = 1
                else:
                    prediction = 0
            
            # Calculate confidence based on predicted class
            confidence = None
            if prediction_proba is not None:
                if prediction == 1:
                    # Fraud prediction - use fraud probability
                    confidence = float(prediction_proba[1])
                else:
                    # Legitimate prediction - use legitimate probability
                    confidence = float(prediction_proba[0])
            
            result = {
                'prediction': int(prediction),
                'is_fraud': bool(prediction),
                'confidence': confidence,
                'message': 'FRAUD DETECTED!' if prediction == 1 else 'Transaction appears legitimate.'
            }
            
            return result
            
        except Exception as e:
            return {"error": f"Prediction error: {str(e)}"}
    
    def predict_batch(self, df):
        """Make predictions for multiple transactions"""
        if self.model is None:
            return {"error": "Model not loaded. Please train the model first."}
        
        try:
            # Preprocess the input
            X_processed = self.preprocessor.preprocess_data(df, training=False)
            
            # Make predictions
            predictions = self.model.predict(X_processed)
            prediction_proba = None
            
            if hasattr(self.model, 'predict_proba'):
                prediction_proba = self.model.predict_proba(X_processed)
                
                # Adjust threshold: if fraud probability > 0.2, classify as fraud
                predictions_adjusted = []
                for i in range(len(prediction_proba)):
                    if prediction_proba[i][1] > 0.2:
                        predictions_adjusted.append(1)
                    else:
                        predictions_adjusted.append(0)
                predictions = np.array(predictions_adjusted)
            
            results = []
            for i, pred in enumerate(predictions):
                # Calculate confidence based on predicted class
                confidence = None
                if prediction_proba is not None:
                    if pred == 1:
                        # Fraud prediction - use fraud probability
                        confidence = float(prediction_proba[i][1])
                    else:
                        # Legitimate prediction - use legitimate probability
                        confidence = float(prediction_proba[i][0])
                
                result = {
                    'prediction': int(pred),
                    'is_fraud': bool(pred),
                    'confidence': confidence
                }
                results.append(result)
            
            return results
            
        except Exception as e:
            return {"error": f"Batch prediction error: {str(e)}"}

if __name__ == "__main__":
    # Test the predictor
    predictor = FraudPredictor()
    
    # Test with sample data
    test_input = {
        'type_trans': 'CASH_OUT',
        'amount': 267289.58,
        'oldbalanceOrg': 397858.58,
        'newbalanceOrig': 130569.0,
        'oldbalanceDest': 3664138.94,
        'newbalanceDest': 3931428.53
    }
    
    result = predictor.predict(**test_input)
    print("Prediction result:", result)
