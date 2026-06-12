from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import pandas as pd
import numpy as np
import json
import os
import random
import requests
from dotenv import load_dotenv
from prediction import FraudPredictor
from visualization import DataVisualizer

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here-change-in-production')

from twilio.rest import Client

def send_twilio_sms_otp(otp, phone_number):
    """Send OTP via Twilio SMS"""
    account_sid = os.environ.get('TWILIO_ACCOUNT_SID')
    auth_token = os.environ.get('TWILIO_AUTH_TOKEN')
    twilio_number = os.environ.get('TWILIO_PHONE_NUMBER')
    
    if account_sid and auth_token and twilio_number and phone_number:
        print(f"DEBUG: Attempting Twilio SMS to {phone_number}", flush=True)
        try:
            client = Client(account_sid, auth_token)
            message = client.messages.create(
                body=f"Your transaction verification OTP is: {otp}",
                from_=twilio_number,
                to=phone_number
            )
            print(f"Twilio SMS sent successfully: {message.sid}", flush=True)
            return True
        except Exception as e:
            print(f"Failed to send SMS via Twilio: {e}", flush=True)
            return False
    else:
        print("Twilio credentials or phone number missing. Falling back to local OTP.", flush=True)
        return False

# Initialize components
predictor = FraudPredictor()
visualizer = DataVisualizer()

# Load data for visualization
df = visualizer.load_data('sample_fraud_data.csv')

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page with data visualization"""
    # Get dashboard statistics
    stats = visualizer.get_dashboard_stats(df)
    
    # Create visualizations
    fraud_dist_html = visualizer.create_fraud_distribution(df)
    type_dist_html = visualizer.create_transaction_type_distribution(df)
    amount_dist_html = visualizer.create_amount_distribution(df)
    correlation_html = visualizer.create_correlation_heatmap(df)
    patterns_html = visualizer.create_fraud_patterns_analysis(df)
    
    return render_template('dashboard.html', 
                         stats=stats,
                         fraud_dist_html=fraud_dist_html,
                         type_dist_html=type_dist_html,
                         amount_dist_html=amount_dist_html,
                         correlation_html=correlation_html,
                         patterns_html=patterns_html)

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    """Real-time prediction page with OTP verification"""
    print(f"DEBUG: Predict route called - Method: {request.method}", flush=True)
    
    if request.method == 'POST':
        print("DEBUG: POST request received", flush=True)
        
        # Check if this is OTP verification
        if 'otp_submit' in request.form:
            print("DEBUG: OTP verification flow", flush=True)
            user_otp = request.form.get('user_otp')
            transaction_data = session.get('transaction_data')
            stored_otp = session.get('generated_otp')
            phone_number = transaction_data.get('phone_number') if transaction_data else None
            
            is_approved = False
            
            if stored_otp and user_otp == str(stored_otp):
                print(f"DEBUG: OTP Verified successfully", flush=True)
                is_approved = True
            else:
                print(f"DEBUG: OTP Verification Failed. Expected: {stored_otp}, Got: {user_otp}", flush=True)
            
            if is_approved:
                # OTP correct - approve transaction
                session.clear()
                return render_template('predict.html', 
                                    verification_result='approved',
                                    message='Transaction Approved after Verification',
                                    transaction_data=transaction_data)
            else:
                # OTP incorrect - block transaction
                session.clear()
                return render_template('predict.html', 
                                    verification_result='blocked',
                                    message='Transaction Blocked due to Security Reasons',
                                    transaction_data=transaction_data)
        
        # Regular prediction flow
        print("DEBUG: Regular prediction flow", flush=True)
        try:
            # Get form data
            type_trans = request.form['type']
            amount = float(request.form['amount'])
            oldbalanceOrg = float(request.form['oldbalanceOrg'])
            newbalanceOrig = float(request.form['newbalanceOrig'])
            oldbalanceDest = float(request.form['oldbalanceDest'])
            newbalanceDest = float(request.form['newbalanceDest'])
            phone_number = request.form.get('phone_number', '')
            
            # Make prediction
            result = predictor.predict(type_trans, amount, oldbalanceOrg, 
                                     newbalanceOrig, oldbalanceDest, newbalanceDest)
            
            print(f"DEBUG: Prediction result: {result}", flush=True)
            
            # Store transaction data in session
            transaction_data = {
                'type': type_trans,
                'amount': amount,
                'oldbalanceOrg': oldbalanceOrg,
                'newbalanceOrig': newbalanceOrig,
                'oldbalanceDest': oldbalanceDest,
                'newbalanceDest': newbalanceDest,
                'phone_number': phone_number
            }
            
            if result['is_fraud']:
                # Generate OTP via Fast2SMS
                print("DEBUG: Fraud detected, generating OTP...", flush=True)
                otp = random.randint(1000, 9999)
                session['generated_otp'] = otp
                session['transaction_data'] = transaction_data
                
                # Write local fallback OTP
                with open('otp.txt', 'w') as f:
                    f.write(str(otp))
                    
                sms_sent = False
                phone_number = "+917702859009"  # Hardcoded destination for OTP
                if phone_number:
                    sms_sent = send_twilio_sms_otp(otp, phone_number)
                
                print(f"OTP Generated: {otp}", flush=True)
                
                return render_template('predict.html', 
                                    result=result,
                                    show_otp=True,
                                    mobile_number=phone_number if phone_number else "+91 XXXXXXX009",
                                    sms_sent=sms_sent,
                                    input_data=request.form)
            else:
                # Legitimate transaction - approve directly
                return render_template('predict.html', 
                                    result=result,
                                    approval_result='approved',
                                    message='Transaction Approved',
                                    input_data=request.form)
        
        except Exception as e:
            error_msg = f"Error processing request: {str(e)}"
            return render_template('predict.html', error=error_msg, 
                                 input_data=request.form)
    
    return render_template('predict.html')

@app.route('/test')
def test():
    return "Flask is working!"

@app.route('/model_analysis')
def model_analysis():
    """Model analysis page"""
    try:
        # Load model results
        with open('model_results.json', 'r') as f:
            model_results = json.load(f)
        
        with open('best_model.txt', 'r') as f:
            best_model = f.read().strip()
        
        print(f"DEBUG: Model results loaded: {model_results}", flush=True)
        print(f"DEBUG: Best model: {best_model}", flush=True)
        
        return render_template('model_analysis.html', 
                             model_results=model_results,
                             best_model=best_model)
    
    except FileNotFoundError:
        error_msg = "Model results not found. Please run train.py first."
        return render_template('model_analysis.html', error=error_msg)

@app.route('/pattern_analysis')
def pattern_analysis():
    """Pattern analysis page"""
    # Create clustering visualization
    clustering_html = visualizer.create_clustering_analysis(df)
    
    # Additional pattern insights
    fraud_by_type = df[df['isFraud'] == 1]['type'].value_counts().to_dict()
    avg_amounts = df.groupby('isFraud')['amount'].mean().to_dict()
    
    return render_template('pattern_analysis.html',
                         clustering_html=clustering_html,
                         fraud_by_type=fraud_by_type,
                         avg_amounts=avg_amounts)

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for predictions"""
    try:
        data = request.get_json()
        
        # Validate input
        required_fields = ['type', 'amount', 'oldbalanceOrg', 
                          'newbalanceOrig', 'oldbalanceDest', 'newbalanceDest']
        
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Make prediction
        result = predictor.predict(
            type_trans=data['type'],
            amount=data['amount'],
            oldbalanceOrg=data['oldbalanceOrg'],
            newbalanceOrig=data['newbalanceOrig'],
            oldbalanceDest=data['oldbalanceDest'],
            newbalanceDest=data['newbalanceDest']
        )
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'model_loaded': predictor.model is not None})

if __name__ == '__main__':
    # Check if model exists
    if not os.path.exists('model.pkl'):
        print("Model not found. Please run train.py first to train the model.")
        print("Run: python train.py")
    else:
        print("Starting Flask application...")
        app.run(debug=True, host='0.0.0.0', port=5000)
