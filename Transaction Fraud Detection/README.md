# Transaction Fraud Detection System

A comprehensive end-to-end Machine Learning web application for detecting fraudulent transactions using multiple algorithms and real-time prediction capabilities.

## Features

- **Multi-Model Training**: Trains 5 different ML algorithms (Logistic Regression, Decision Tree, KNN, SVM, Random Forest)
- **Best Model Selection**: Automatically selects the best model based on F1 Score
- **Real-time Prediction**: Instant fraud detection on new transactions
- **Interactive Dashboard**: Comprehensive data visualization and analysis
- **Pattern Analysis**: Unsupervised learning for hidden fraud patterns
- **Model Comparison**: Detailed performance metrics and visualization

## Project Structure

```
final-ds-project/
├── app.py                 # Flask web application
├── train.py              # Model training script
├── preprocessing.py      # Data preprocessing module
├── prediction.py         # Prediction module
├── visualization.py      # Data visualization module
├── requirements.txt      # Python dependencies
├── sample_fraud_data.csv # Dataset (do not modify)
├── model.pkl            # Trained model (generated)
├── label_encoder.pkl    # Label encoder (generated)
├── scaler.pkl           # Feature scaler (generated)
├── model_results.json   # Model performance results (generated)
├── best_model.txt       # Best model name (generated)
├── templates/           # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── dashboard.html
│   ├── predict.html
│   ├── model_analysis.html
│   └── pattern_analysis.html
└── static/              # Static files (CSS, JS, images)
```

## Installation

1. **Install Python Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Train the Model:**
   ```bash
   python train.py
   ```
   This will:
   - Load and preprocess the dataset
   - Train all 5 ML models
   - Evaluate and compare their performance
   - Save the best model (Random Forest) as `model.pkl`
   - Save preprocessing objects and results

3. **Run the Web Application:**
   ```bash
   python app.py
   ```
   The application will start at `http://localhost:5000`

## Web Application Pages

### 1. Home Page (`/`)
- Overview of the system
- Key features and technology stack
- Quick navigation to all sections

### 2. Dashboard (`/dashboard`)
- **Fraud vs Non-Fraud Distribution**: Pie chart showing transaction breakdown
- **Transaction Type Distribution**: Bar chart of different transaction types
- **Amount Distribution**: Histogram analysis of transaction amounts
- **Correlation Heatmap**: Feature correlation matrix
- **Fraud Patterns Analysis**: Multi-panel visualization of fraud patterns

### 3. Real-time Prediction (`/predict`)
- Input form for 7 required features:
  - step, type, amount, oldbalanceOrg, newbalanceOrig, oldbalanceDest, newbalanceDest
- Instant fraud detection with confidence scores
- Clear visual feedback for results

### 4. Model Analysis (`/model_analysis`)
- Performance comparison table for all 5 models
- Accuracy, Precision, Recall, and F1 Score metrics
- Interactive charts (bar, doughnut, radar)
- Best model highlighting (Random Forest)

### 5. Pattern Analysis (`/pattern_analysis`)
- K-Means clustering visualization
- Fraud patterns by transaction type
- Average transaction amounts analysis
- Anomaly detection methodology
- Fraud prevention recommendations

## Features Used

The system uses exactly 7 features for prediction:
1. **step**: Time unit of the transaction
2. **type**: Transaction type (CASH_IN, CASH_OUT, DEBIT, PAYMENT, TRANSFER)
3. **amount**: Transaction amount
4. **oldbalanceOrg**: Initial balance before transaction
5. **newbalanceOrig**: Balance after transaction
6. **oldbalanceDest**: Recipient's initial balance
7. **newbalanceDest**: Recipient's balance after transaction

## Models Trained

1. **Logistic Regression**: Linear classification model
2. **Decision Tree**: Tree-based decision rules
3. **KNN**: K-Nearest Neighbors algorithm
4. **SVM**: Support Vector Machine
5. **Random Forest**: Ensemble of decision trees (Best Performer)

## Evaluation Metrics

- **Accuracy**: Overall correct predictions
- **Precision**: True positives / (True positives + False positives)
- **Recall**: True positives / (True positives + False negatives)
- **F1 Score**: Harmonic mean of precision and recall

## API Endpoints

- `POST /api/predict`: JSON API for predictions
- `GET /api/health`: Health check endpoint

## Important Notes

- **Training is done only once** using `train.py`
- **Web app loads the saved model** - no retraining on startup
- **Dataset should not be modified** - use as provided
- **Same preprocessing** is applied during training and prediction
- **Random Forest** is expected to be the best performing model

## Technology Stack

- **Backend**: Flask, Scikit-learn, Pandas, NumPy
- **Visualization**: Plotly, Matplotlib, Seaborn
- **Frontend**: Bootstrap 5, Font Awesome
- **ML Models**: Logistic Regression, Decision Tree, KNN, SVM, Random Forest

## Usage Example

1. Train the models:
   ```bash
   python train.py
   ```

2. Start the web app:
   ```bash
   python app.py
   ```

3. Open browser and navigate to `http://localhost:5000`

4. Use the prediction page with sample data:
   - step: 37
   - type: CASH_OUT
   - amount: 267289.58
   - oldbalanceOrg: 397858.58
   - newbalanceOrig: 130569.0
   - oldbalanceDest: 3664138.94
   - newbalanceDest: 3931428.53

## File Dependencies

The following files are generated during training and must exist for the web app to work:
- `model.pkl` - Trained Random Forest model
- `label_encoder.pkl` - Fitted label encoder
- `scaler.pkl` - Fitted feature scaler
- `model_results.json` - Model performance results
- `best_model.txt` - Name of the best model

If these files are missing, run `python train.py` first.
