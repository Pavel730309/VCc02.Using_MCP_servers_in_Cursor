from flask import Flask, request, jsonify
from flask_cors import CORS
import random
import time

app = Flask(__name__)
CORS(app)

@app.route('/ping', methods=['GET'])
def ping():
    """Возвращает статус API с временной меткой"""
    return jsonify({
        "ok": True,
        "ts": int(time.time())
    })

@app.route('/flip', methods=['GET'])
def flip():
    """Возвращает случайный результат подбрасывания монетки"""
    result = random.choice(['heads', 'tails'])
    return jsonify({
        "result": result
    })

@app.route('/echo', methods=['POST'])
def echo():
    """Принимает JSON и возвращает его обратно"""
    try:
        data = request.get_json()
        if data is None:
            return jsonify({"error": "No JSON data provided"}), 400
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    """Проверка здоровья API"""
    return jsonify({"status": "healthy"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

