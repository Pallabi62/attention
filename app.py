import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from models import db, AttentionData
from ml_model import predict_attention

app = Flask(__name__)
CORS(app)

# Use PostgreSQL if available, otherwise fallback to local SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///local_fallback.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/predict', methods=['POST'])
def predict():
    data = request.json
    if not data or 'gaze_x' not in data or 'gaze_y' not in data:
        return jsonify({'error': 'Missing gaze_x or gaze_y'}), 400

    try:
        gaze_x = float(data['gaze_x'])
        gaze_y = float(data['gaze_y'])
    except ValueError:
        return jsonify({'error': 'Invalid coordinates format'}), 400

    # Get attention score from the ML model
    score = predict_attention(gaze_x, gaze_y)

    # Save to database
    record = AttentionData(gaze_x=gaze_x, gaze_y=gaze_y, attention_score=score)
    db.session.add(record)
    db.session.commit()

    return jsonify({
        'attention_score': score,
        'gaze_x': gaze_x,
        'gaze_y': gaze_y
    })

@app.route('/api/export/powerbi', methods=['GET'])
def export_powerbi():
    records = AttentionData.query.all()
    return jsonify([record.to_dict() for record in records])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
