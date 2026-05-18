from flask import Flask, request, jsonify
from prediction.predictor import predict_delay

app = Flask(__name__)

@app.route('/predict', methods=['POST'])
def predict():
    data = request.get_json()
    # Add validation for input data here
    prediction = predict_delay(data)
    return jsonify({'prediction': prediction})

if __name__ == '__main__':
    app.run(port=5000)
