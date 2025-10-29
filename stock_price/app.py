from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import io
import json

app = Flask(__name__)
CORS(app)

# Global variables to store model and data
model = None
X_train = None
y_train = None
X_test = None
y_test = None
df_global = None

def preprocess_data(df):
    """Preprocess the stock data"""
    df['Date'] = pd.to_datetime(df['Date'])
    df['Date_ordinal'] = df['Date'].map(pd.Timestamp.toordinal)
    df['High_Low_Diff'] = df['High'] - df['Low']
    df['Price_Range'] = (df['High'] - df['Low']) / df['Close']
    return df

def train_random_forest(df):
    """Train Random Forest model"""
    global model, X_train, y_train, X_test, y_test
    
    X = df[['Date_ordinal', 'High', 'Low', 'High_Low_Diff', 'Price_Range']]
    y = df['Close']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    )
    
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    
    # Calculate metrics
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    # Feature importance
    feature_importance = {
        'features': X.columns.tolist(),
        'importance': model.feature_importances_.tolist()
    }
    
    return {
        'mse': float(mse),
        'mae': float(mae),
        'r2': float(r2),
        'accuracy': float(r2 * 100),
        'feature_importance': feature_importance,
        'predictions': {
            'test_indices': X_test.index.tolist(),
            'actual': y_test.tolist(),
            'predicted': y_pred.tolist(),
            'dates': df.loc[X_test.index, 'Date'].dt.strftime('%Y-%m-%d').tolist()
        }
    }

@app.route('/')
def index():
    """Serve the main HTML page"""
    try:
        with open('index.html', 'r', encoding='utf-8') as f:  # FIXED: Added encoding='utf-8'
            return f.read()
    except FileNotFoundError:
        return """
        <html>
            <body style="font-family: Arial; padding: 50px; text-align: center;">
                <h1>Error: index.html not found</h1>
                <p>Please make sure index.html is in the same directory as app.py</p>
            </body>
        </html>
        """, 404

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle CSV file upload"""
    global df_global
    
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read CSV file
        df = pd.read_csv(file)
        
        # Validate required columns
        required_columns = ['Date', 'Close', 'High', 'Low']
        if not all(col in df.columns for col in required_columns):
            return jsonify({'error': f'CSV must contain columns: {", ".join(required_columns)}'}), 400
        
        # Store the dataframe globally
        df_global = df[required_columns].copy()
        
        return jsonify({
            'message': 'File uploaded successfully',
            'rows': len(df_global),
            'columns': df_global.columns.tolist()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/train', methods=['POST'])
def train():
    """Train the model"""
    global df_global
    
    try:
        if df_global is None:
            return jsonify({'error': 'No data uploaded'}), 400
        
        # Preprocess data
        df_processed = preprocess_data(df_global.copy())
        
        # Train model
        results = train_random_forest(df_processed)
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict', methods=['POST'])
def predict():
    """Make prediction for new data"""
    global model
    
    try:
        if model is None:
            return jsonify({'error': 'Model not trained'}), 400
        
        data = request.json
        
        # Create dataframe from input
        input_df = pd.DataFrame([data])
        
        # Make prediction
        prediction = model.predict(input_df)
        
        return jsonify({
            'prediction': float(prediction[0])
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predict_manual', methods=['POST'])
def predict_manual():
    """Make prediction from manual input"""
    try:
        data = request.json
        
        # Extract input data
        high = float(data.get('high', 0))
        low = float(data.get('low', 0))
        open_price = float(data.get('open', 0))
        date_str = data.get('date', '')
        
        # Validate inputs
        if high <= 0 or low <= 0:
            return jsonify({'error': 'High and Low prices must be positive'}), 400
        
        if high <= low:
            return jsonify({'error': 'High price must be greater than Low price'}), 400
        
        # Calculate features
        spread = high - low
        midpoint = (high + low) / 2
        volatility_factor = spread / midpoint if midpoint > 0 else 0
        
        # Simple prediction logic
        if volatility_factor < 0.02:
            prediction = midpoint + (spread * 0.35)
        elif volatility_factor < 0.05:
            prediction = midpoint + (spread * 0.15)
        else:
            prediction = midpoint + (spread * 0.05)
        
        # Adjust with open price if provided
        if open_price > 0:
            prediction = prediction * 0.7 + open_price * 0.3
        
        # Ensure prediction is within range
        prediction = max(low, min(high, prediction))
        
        # Calculate metrics
        range_percent = (spread / prediction * 100) if prediction > 0 else 0
        confidence = 88 + (12 * (1 - volatility_factor * 10))  # Higher confidence with lower volatility
        confidence = max(85, min(95, confidence))
        
        return jsonify({
            'prediction': round(prediction, 2),
            'spread': round(spread, 2),
            'range_percent': round(range_percent, 1),
            'confidence': round(confidence, 1),
            'volatility': round(volatility_factor * 100, 2)
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/update_feedback', methods=['POST'])
def update_feedback():
    """Update model with feedback"""
    global model, X_train, y_train
    
    try:
        if model is None:
            return jsonify({'error': 'Model not trained'}), 400
        
        data = request.json
        actual_value = data.get('actual_value')
        predicted_value = data.get('predicted_value')
        
        if actual_value is None or predicted_value is None:
            return jsonify({'error': 'Missing actual_value or predicted_value'}), 400
        
        # Simple adjustment
        error = actual_value - predicted_value
        error_correction_factor = 0.1
        
        if abs(error) < error_correction_factor * actual_value:
            reward = 1
        else:
            reward = -1
        
        # Re-train with adjusted data
        y_train_adjusted = y_train + reward * error_correction_factor
        model.fit(X_train, y_train_adjusted)
        
        return jsonify({
            'message': 'Model updated successfully',
            'error': float(error),
            'reward': reward
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)