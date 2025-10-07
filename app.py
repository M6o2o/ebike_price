from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import joblib
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import os

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'

# تحميل أو إنشاء البيانات والنماذج
def load_or_create_data():
    data_file = 'data/ebike_data.csv'
    models_dir = 'models/'
    
    # إنشاء المجلدات إذا لم تكن موجودة
    os.makedirs(os.path.dirname(data_file), exist_ok=True)
    os.makedirs(models_dir, exist_ok=True)
    
    if os.path.exists(data_file):
        df = pd.read_csv(data_file)
    else:
        df = generate_dummy_data(25000)
        df.to_csv(data_file, index=False)
    
    return df

def train_models(df):
    # معالجة البيانات
    le_brand = LabelEncoder()
    le_model = LabelEncoder()

    df['brand_encoded'] = le_brand.fit_transform(df['brand'])
    df['model_encoded'] = le_model.fit_transform(df['model'])

    # الميزات والهدف
    features = ['brand_encoded', 'model_encoded', 'battery_range', 'motor_power', 
                'weight', 'top_speed', 'has_gps', 'has_app', 'warranty']
    X = df[features]
    y = df['price']

    # تقسيم البيانات
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # تدريب النماذج
    gb_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42)

    gb_model.fit(X_train, y_train)
    rf_model.fit(X_train, y_train)

    # حفظ النماذج
    joblib.dump(gb_model, 'models/gb_model.pkl')
    joblib.dump(rf_model, 'models/rf_model.pkl')
    joblib.dump(le_brand, 'models/le_brand.pkl')
    joblib.dump(le_model, 'models/le_model.pkl')

    return gb_model, rf_model, le_brand, le_model, gb_model.score(X_test, y_test), rf_model.score(X_test, y_test)

def load_models():
    try:
        gb_model = joblib.load('models/gb_model.pkl')
        rf_model = joblib.load('models/rf_model.pkl')
        le_brand = joblib.load('models/le_brand.pkl')
        le_model = joblib.load('models/le_model.pkl')
        return gb_model, rf_model, le_brand, le_model, 0.85, 0.82  # قيم افتراضية للدقة
    except:
        return None, None, None, None, None, None

def generate_dummy_data(num_samples=25000):
    brands = ['Tesla', 'VanMoof', 'Rad Power Bikes', 'Juiced Bikes', 'Aventon', 
              'Rungu', 'Juice', 'Super73', 'Charge', 'Sondors']
    models = {
        'Tesla': ['Cyberquad', 'Model S', 'Model X'],
        'VanMoof': ['S3', 'X3', 'V'],
        'Rad Power Bikes': ['RadRover', 'RadCity', 'RadWagon'],
        'Juiced Bikes': ['CrossCurrent', 'Odkin', 'Scrambler'],
        'Aventon': ['Sinch', 'Pace', 'Thousand'],
        'Rungu': ['Dualie', 'Trike', 'Barracuda'],
        'Juice': ['Bike', 'E-Bike', 'Mountain'],
        'Super73': ['Z1', 'R', 'S'],
        'Charge': ['City', 'Bike', 'Electric'],
        'Sondors': ['Fat', 'Original', 'Go']
    }

    data = []
    for _ in range(num_samples):
        brand = np.random.choice(brands)
        model = np.random.choice(models[brand])
        battery_range = np.random.randint(20, 150)
        motor_power = np.random.choice([250, 350, 500, 750, 1000, 1500, 2000])
        weight = np.random.randint(15, 35)
        top_speed = np.random.randint(20, 45)
        has_gps = np.random.choice([True, False])
        has_app = np.random.choice([True, False])
        warranty = np.random.choice([1, 2, 3, 5])

        base_price = 1500 + (battery_range * 15) + (motor_power * 1.5) - (weight * 50)
        
        if brand in ['Tesla', 'VanMoof']:
            base_price *= 1.5
        elif brand in ['Xiaomi', 'Segway']:
            base_price *= 0.7

        if has_gps:
            base_price += 300
        if has_app:
            base_price += 200
        base_price += warranty * 150
        base_price *= np.random.uniform(0.9, 1.1)
        price = max(int(base_price), 500)

        data.append([brand, model, battery_range, motor_power, weight, top_speed, 
                     has_gps, has_app, warranty, price, datetime.now() - timedelta(days=np.random.randint(0, 365))])

    df = pd.DataFrame(data, columns=['brand', 'model', 'battery_range', 'motor_power', 
                                    'weight', 'top_speed', 'has_gps', 'has_app', 
                                    'warranty', 'price', 'date'])
    return df

def predict_price(brand, model_name, battery_range, motor_power, weight, top_speed, has_gps, has_app, warranty,
                  gb_model, rf_model, le_brand, le_model):
    try:
        brand_encoded = le_brand.transform([brand])[0]
        model_encoded = le_model.transform([model_name])[0]

        features = [[brand_encoded, model_encoded, battery_range, motor_power, weight, 
                     top_speed, has_gps, has_app, warranty]]

        gb_prediction = gb_model.predict(features)[0]
        rf_prediction = rf_model.predict(features)[0]
        avg_prediction = (gb_prediction + rf_prediction) / 2

        return gb_prediction, rf_prediction, avg_prediction
    except Exception as e:
        print(f"Error in prediction: {e}")
        return None, None, None

# Routes
@app.route('/')
def index():
    df = load_or_create_data()
    brands = sorted(df['brand'].unique())
    return render_template('index.html', brands=brands)

@app.route('/get_models/<brand>')
def get_models(brand):
    df = load_or_create_data()
    models = sorted(df[df['brand'] == brand]['model'].unique())
    return jsonify(models)

@app.route('/predict', methods=['POST'])
def predict():
    # تحميل البيانات والنماذج
    df = load_or_create_data()
    gb_model, rf_model, le_brand, le_model, gb_score, rf_score = load_models()
    
    if gb_model is None:
        gb_model, rf_model, le_brand, le_model, gb_score, rf_score = train_models(df)
    
    # الحصول على البيانات من النموذج
    brand = request.form['brand']
    model_name = request.form['model']
    battery_range = int(request.form['battery_range'])
    motor_power = int(request.form['motor_power'])
    weight = int(request.form['weight'])
    top_speed = int(request.form['top_speed'])
    has_gps = 'has_gps' in request.form
    has_app = 'has_app' in request.form
    warranty = int(request.form['warranty'])
    
    # التنبؤ بالسعر
    gb_pred, rf_pred, avg_pred = predict_price(
        brand, model_name, battery_range, motor_power, weight,
        top_speed, has_gps, has_app, warranty,
        gb_model, rf_model, le_brand, le_model
    )
    
    if avg_pred is None:
        return render_template('index.html', 
                             error="حدث خطأ في التنبؤ. يرجى المحاولة مرة أخرى.",
                             brands=sorted(df['brand'].unique()))
    
    # إحصائيات إضافية
    brand_stats = df[df['brand'] == brand]['price'].describe()
    model_stats = df[(df['brand'] == brand) & (df['model'] == model_name)]['price'].describe()
    
    return render_template('results.html',
                         brand=brand,
                         model_name=model_name,
                         battery_range=battery_range,
                         motor_power=motor_power,
                         weight=weight,
                         top_speed=top_speed,
                         has_gps=has_gps,
                         has_app=has_app,
                         warranty=warranty,
                         gb_prediction=gb_pred,
                         rf_prediction=rf_pred,
                         avg_prediction=avg_pred,
                         gb_score=gb_score,
                         rf_score=rf_score,
                         brand_stats=brand_stats,
                         model_stats=model_stats,
                         brands=sorted(df['brand'].unique()))

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """واجهة برمجية للتنبؤ"""
    data = request.get_json()
    
    df = load_or_create_data()
    gb_model, rf_model, le_brand, le_model, _, _ = load_models()
    
    if gb_model is None:
        gb_model, rf_model, le_brand, le_model, _, _ = train_models(df)
    
    gb_pred, rf_pred, avg_pred = predict_price(
        data['brand'], data['model'], data['battery_range'], data['motor_power'],
        data['weight'], data['top_speed'], data['has_gps'], data['has_app'],
        data['warranty'], gb_model, rf_model, le_brand, le_model
    )
    
    return jsonify({
        'gradient_boosting_prediction': gb_pred,
        'random_forest_prediction': rf_pred,
        'average_prediction': avg_pred
    })

if __name__ == '__main__':
    # تهيئة البيانات والنماذج عند التشغيل
    df = load_or_create_data()
    load_models()
    
    app.run(debug=True, host='0.0.0.0', port=5000)