from flask import Flask, request, jsonify, render_template
import cv2
import sqlite3
import json
from datetime import datetime
import os
from model import detect_dogs

app = Flask(__name__)

# Создаём папку static
os.makedirs('static', exist_ok=True)

# Инициализация SQLite
def init_db():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS requests
                 (timestamp TEXT, result TEXT, dog_count INTEGER)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400

    file = request.files['image']
    image_bytes = file.read()

    # Обработка через модель
    output_img, dog_count = detect_dogs(image_bytes)

    # Сохраняем результат
    result_path = 'static/result.jpg'
    cv2.imwrite(result_path, output_img)

    # Запись в историю
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    result_data = json.dumps({'dog_count': dog_count})
    c.execute('INSERT INTO requests (timestamp, result, dog_count) VALUES (?, ?, ?)',
              (timestamp, result_data, dog_count))
    conn.commit()
    conn.close()

    return jsonify({
        'count': dog_count,
        'result_image': '/static/result.jpg'
    })

@app.route('/history')
def history():
    conn = sqlite3.connect('history.db')
    c = conn.cursor()
    c.execute('SELECT timestamp, dog_count FROM requests ORDER BY timestamp DESC')
    rows = c.fetchall()
    conn.close()
    return jsonify(rows)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)