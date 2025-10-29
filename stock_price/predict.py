"""
Standalone Stock Price Prediction Script
Usage: python predict.py --file stock_data.csv --predict-days 5
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import argparse
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import warnings
warnings.filterwarnings('ignore')

class StockPredictor:
    def __init__(self, file_path):
        """Initialize the Stock Predictor"""
        self.file_path = file_path
        self.df = None
        self.model = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        
    def load_data(self):
        """Load and validate stock data"""
        print(f"\n{'='*60}")
        print("Loading Stock Data...")
        print(f"{'='*60}")
        
        try:
            self.df = pd.read_csv(self.file_path)
            
            # Validate required columns
            required_cols = ['Date', 'Close', 'High', 'Low']
            missing_cols = [col for col in required_cols if col not in self.df.columns]
            
            if missing_cols:
                raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")
            
            # Convert date and sort
            self.df['Date'] = pd.to_datetime(self.df['Date'])
            self.df = self.df.sort_values('Date').reset_index(drop=True)
            
            print(f"✓ Successfully loaded {len(self.df)} records")
            print(f"✓ Date range: {self.df['Date'].min()} to {self.df['Date'].max()}")
            print(f"✓ Price range: ${self.df['Close'].min():.2f} - ${self.df['Close'].max():.2f}")
            
            return True
            
        except Exception as e:
            print(f"✗ Error loading data: {str(e)}")
            return False
    
    def preprocess_data(self):
        """Preprocess and engineer features"""
        print(f"\n{'='*60}")
        print("Preprocessing Data & Engineering Features...")
        print(f"{'='*60}")
        
        # Create ordinal date feature
        self.df['Date_ordinal'] = self.df['Date'].map(pd.Timestamp.toordinal)
        
        # Engineer additional features
        self.df['High_Low_Diff'] = self.df['High'] - self.df['Low']
        self.df['Price_Range'] = (self.df['High'] - self.df['Low']) / self.df['Close']
        
        # Moving averages
        self.df['MA_5'] = self.df['Close'].rolling(window=5, min_periods=1).mean()
        self.df['MA_10'] = self.df['Close'].rolling(window=10, min_periods=1).mean()
        
        # Volatility
        self.df['Volatility'] = self.df['Close'].rolling(window=5, min_periods=1).std()
        
        # Price momentum
        self.df['Momentum'] = self.df['Close'].diff(periods=1).fillna(0)
        
        print("✓ Created features:")
        print("  - Date_ordinal")
        print("  - High_Low_Diff")
        print("  - Price_Range")
        print("  - Moving Averages (5, 10)")
        print("  - Volatility")
        print("  - Momentum")
    
    def train_model(self):
        """Train Random Forest model"""
        print(f"\n{'='*60}")
        print("Training Random Forest Model...")
        print(f"{'='*60}")
        
        # Select features
        features = ['Date_ordinal', 'High', 'Low', 'High_Low_Diff', 
                   'Price_Range', 'MA_5', 'MA_10', 'Volatility', 'Momentum']
        
        X = self.df[features]
        y = self.df['Close']
        
        # Split data
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, shuffle=False
        )
        
        # Train model
        self.model = RandomForestRegressor(
            n_estimators=100,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        print("✓ Training in progress...")
        self.model.fit(self.X_train, self.y_train)
        print("✓ Model trained successfully!")
        
        # Evaluate
        self.evaluate_model()
    
    def evaluate_model(self):
        """Evaluate model performance"""
        print(f"\n{'='*60}")
        print("Model Performance Metrics")
        print(f"{'='*60}")
        
        # Predictions
        y_pred_train = self.model.predict(self.X_train)
        y_pred_test = self.model.predict(self.X_test)
        
        # Training metrics
        train_r2 = r2_score(self.y_train, y_pred_train)
        train_mse = mean_squared_error(self.y_train, y_pred_train)
        train_mae = mean_absolute_error(self.y_train, y_pred_train)
        
        # Testing metrics
        test_r2 = r2_score(self.y_test, y_pred_test)
        test_mse = mean_squared_error(self.y_test, y_pred_test)
        test_mae = mean_absolute_error(self.y_test, y_pred_test)
        
        print("\nTraining Set:")
        print(f"  R² Score:  {train_r2:.4f}")
        print(f"  MSE:       ${train_mse:.2f}")
        print(f"  MAE:       ${train_mae:.2f}")
        
        print("\nTesting Set:")
        print(f"  R² Score:  {test_r2:.4f}")
        print(f"  MSE:       ${test_mse:.2f}")
        print(f"  MAE:       ${test_mae:.2f}")
        print(f"  Accuracy:  {test_r2 * 100:.2f}%")
        
        # Feature importance
        self.show_feature_importance()
    
    def show_feature_importance(self):
        """Display feature importance"""
        print(f"\n{'='*60}")
        print("Feature Importance")
        print(f"{'='*60}")
        
        features = ['Date_ordinal', 'High', 'Low', 'High_Low_Diff', 
                   'Price_Range', 'MA_5', 'MA_10', 'Volatility', 'Momentum']
        
        importance_df = pd.DataFrame({
            'Feature': features,
            'Importance': self.model.feature_importances_
        }).sort_values('Importance', ascending=False)
        
        for _, row in importance_df.iterrows():
            bar = '█' * int(row['Importance'] * 100)
            print(f"{row['Feature']:15s} {bar} {row['Importance']:.4f}")
    
    def plot_results(self):
        """Plot actual vs predicted prices"""
        print(f"\n{'='*60}")
        print("Generating Visualization...")
        print(f"{'='*60}")
        
        y_pred = self.model.predict(self.X_test)
        
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # Plot 1: Time series
        test_indices = self.X_test.index
        test_dates = self.df.loc[test_indices, 'Date']
        
        axes[0].plot(self.df['Date'], self.df['Close'], 
                    label='Historical Prices', color='blue', alpha=0.6, linewidth=1.5)
        axes[0].scatter(test_dates, self.y_test, 
                       color='red', label='Actual Test Prices', s=50, alpha=0.7)
        axes[0].plot(test_dates, y_pred, 
                    color='green', label='Predicted Prices', linewidth=2, alpha=0.8)
        
        axes[0].set_xlabel('Date', fontsize=12)
        axes[0].set_ylabel('Stock Price ($)', fontsize=12)
        axes[0].set_title('Stock Price Prediction - Time Series', fontsize=14, fontweight='bold')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        
        # Plot 2: Actual vs Predicted scatter
        axes[1].scatter(self.y_test, y_pred, alpha=0.6, s=50)
        axes[1].plot([self.y_test.min(), self.y_test.max()], 
                    [self.y_test.min(), self.y_test.max()], 
                    'r--', linewidth=2, label='Perfect Prediction')
        
        axes[1].set_xlabel('Actual Price ($)', fontsize=12)
        axes[1].set_ylabel('Predicted Price ($)', fontsize=12)
        axes[1].set_title('Actual vs Predicted Prices', fontsize=14, fontweight='bold')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('stock_prediction_results.png', dpi=300, bbox_inches='tight')
        print("✓ Plot saved as 'stock_prediction_results.png'")
        plt.show()
    
    def predict_future(self, days=5):
        """Predict future stock prices"""
        print(f"\n{'='*60}")
        print(f"Predicting Next {days} Days")
        print(f"{'='*60}")
        
        last_row = self.df.iloc[-1]
        last_date = last_row['Date']
        
        predictions = []
        
        for i in range(1, days + 1):
            future_date = last_date + pd.Timedelta(days=i)
            future_ordinal = pd.Timestamp.toordinal(future_date)
            
            # Use last known values for other features
            features = {
                'Date_ordinal': future_ordinal,
                'High': last_row['High'],
                'Low': last_row['Low'],
                'High_Low_Diff': last_row['High_Low_Diff'],
                'Price_Range': last_row['Price_Range'],
                'MA_5': last_row['MA_5'],
                'MA_10': last_row['MA_10'],
                'Volatility': last_row['Volatility'],
                'Momentum': last_row['Momentum']
            }
            
            X_future = pd.DataFrame([features])
            predicted_price = self.model.predict(X_future)[0]
            
            predictions.append({
                'Date': future_date.strftime('%Y-%m-%d'),
                'Predicted_Price': f"${predicted_price:.2f}"
            })
            
            print(f"  Day {i} ({future_date.strftime('%Y-%m-%d')}): ${predicted_price:.2f}")
        
        return predictions
    
    def save_predictions(self, predictions):
        """Save predictions to CSV"""
        pred_df = pd.DataFrame(predictions)
        pred_df.to_csv('future_predictions.csv', index=False)
        print(f"\n✓ Predictions saved to 'future_predictions.csv'")

def main():
    parser = argparse.ArgumentParser(description='Stock Price Prediction using Random Forest')
    parser.add_argument('--file', type=str, required=True, help='Path to stock data CSV file')
    parser.add_argument('--predict-days', type=int, default=5, help='Number of days to predict (default: 5)')
    parser.add_argument('--no-plot', action='store_true', help='Skip plotting results')
    
    args = parser.parse_args()
    
    # Create predictor
    predictor = StockPredictor(args.file)
    
    # Load and process data
    if not predictor.load_data():
        return
    
    predictor.preprocess_data()
    
    # Train model
    predictor.train_model()
    
    # Plot results
    if not args.no_plot:
        predictor.plot_results()
    
    # Future predictions
    predictions = predictor.predict_future(days=args.predict_days)
    predictor.save_predictions(predictions)
    
    print(f"\n{'='*60}")
    print("✓ Analysis Complete!")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()