# app.py - The main Python backend file
import pandas as pd
from faker import Faker
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
import numpy as np
from flask import Flask, request, jsonify, render_template

# --- 1. Generative Model for Synthetic Data ---
# Initialize Faker to generate fake data
fake = Faker()

def generate_synthetic_data(num_transactions=10000):
    """
    Generates a synthetic financial transaction dataset.
    This replaces sensitive real-world data.
    """
    transactions = []
    # Create realistic data
    for i in range(num_transactions):
        user_id = fake.uuid4()
        transaction_id = fake.uuid4()
        timestamp = fake.date_time_this_year()
        amount = round(np.random.uniform(5.0, 500.0), 2)
        currency = fake.currency_code()
        
        # Introduce a class imbalance: make fraud a rare event (~1%)
        is_fraud = np.random.choice([0, 1], p=[0.99, 0.01])
        
        transactions.append({
            'transaction_id': transaction_id,
            'user_id': user_id,
            'timestamp': timestamp,
            'amount': amount,
            'currency': currency,
            'is_fraud': is_fraud
        })
    
    df = pd.DataFrame(transactions)
    
    # Feature engineering for the model
    df['hour_of_day'] = df['timestamp'].dt.hour
    
    return df

# --- 2. Train the Fraud Detection Model ---
def train_model():
    print("Generating synthetic dataset...")
    data = generate_synthetic_data()
    print("Dataset generated successfully.")
    
    # Define features and target
    X = data[['amount', 'hour_of_day']]
    y = data['is_fraud']
    
    # Split the data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Train a RandomForestClassifier
    print("Training the fraud detection model...")
    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    model.fit(X_train, y_train)
    print("Model training complete.")
    
    # Evaluate the model
    y_pred = model.predict(X_test)
    print("\nModel Evaluation Report:")
    print(classification_report(y_test, y_pred))
    
    return model

# --- 3. Flask Application and API ---
app = Flask(__name__, static_folder='static', template_folder='templates')

# Train the model once when the application starts
fraud_model = train_model()

@app.route('/')
def home():
    """Serves the main HTML page."""
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    """API endpoint to predict fraud on a new transaction."""
    try:
        data = request.json
        amount = float(data.get('amount'))
        # Get hour of day from current time for real-time prediction
        import datetime
        hour_of_day = datetime.datetime.now().hour
        
        # Prepare the data for prediction
        input_data = pd.DataFrame([[amount, hour_of_day]], columns=['amount', 'hour_of_day'])
        
        # Make the prediction
        prediction = fraud_model.predict(input_data)[0]
        prediction_proba = fraud_model.predict_proba(input_data)[0][1]
        
        result = "Fraudulent" if prediction == 1 else "Genuine"
        
        return jsonify({
            'prediction': result,
            'confidence': round(prediction_proba * 100, 2)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

if __name__ == '__main__':
    # To run the app, you need to create the 'templates' and 'static' folders
    # and place the front-end files inside them.
    # Run the Flask app
    app.run(debug=True)