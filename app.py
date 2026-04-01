from bottle import Bottle, run, template, request
import json
import requests
import numpy as np
from sklearn.linear_model import LinearRegression

app = Bottle()

# Coin name mapping (UI → API)
coin_map = {
    "bitcoin": "bitcoin",
    "ethereum": "ethereum",
    "dogecoin": "dogecoin",
    "litecoin": "litecoin",
    "ripple": "ripple"   # Ripple (XRP)
}

# Get real-time data from CoinGecko
def get_crypto_data(coin):
    url = f"https://api.coingecko.com/api/v3/coins/{coin}/market_chart?vs_currency=usd&days=7"
    response = requests.get(url)
    data = response.json()

    prices = data['prices']

    labels = []
    price_values = []

    for i, item in enumerate(prices):
        labels.append(i + 1)
        price_values.append(item[1])

    return labels, price_values

# Train model using live data
def train_model(labels, prices):
    X = np.array(labels).reshape(-1, 1)
    y = np.array(prices)

    model = LinearRegression()
    model.fit(X, y)

    return model

# Home route
@app.route('/')
def home():
    labels, prices = get_crypto_data("bitcoin")

    labels_str = [f"Day {i}" for i in labels]

    return template(
        'home',
        prediction=None,
        coin="bitcoin",
        labels=json.dumps(labels_str),
        prices=json.dumps(prices)
    )

# ✅ Prediction route
@app.route('/predict', method='POST')
def predict():
    coin_input = request.forms.get('coin').lower()
    day = int(request.forms.get('day'))

    # Map coin name
    coin = coin_map.get(coin_input, "bitcoin")

    # 🔥 Get live data
    labels, prices = get_crypto_data(coin)

    # 🔥 Train model
    model = train_model(labels, prices)

    # 🔥 Predict
    predicted_price = model.predict([[day]])[0]

    # Prepare graph
    labels_str = [f"Day {i}" for i in labels]
    labels_str.append("Predicted")

    prices.append(predicted_price)

    return template(
        'home',
        prediction=round(predicted_price, 2),
        coin=coin,
        labels=json.dumps(labels_str),
        prices=json.dumps(prices)
    )

import os

port = int(os.environ.get("PORT", 10000))
run(app, host='0.0.0.0', port=port)