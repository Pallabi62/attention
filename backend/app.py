import os
import cv2
import numpy as np
import base64
from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, AttentionLog
from attention_tracker import get_attention_score

app = Flask(__name__)
CORS(app)

# Database Configuration (PostgreSQL)
# User should replace with their actual database credentials when running locally.
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'postgresql://user:password@localhost/attention_db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/api/process-frame', methods=['POST'])
def process_frame():
    try:
        data = request.json
        image_data = data.get('image')
        context = data.get('context', 'general') # Context e.g., 'reading', 'watching_video'

        if not image_data:
            return jsonify({'error': 'No image data provided'}), 400

        # Decode base64 image
        encoded_data = image_data.split(',')[1] if ',' in image_data else image_data
        nparr = np.frombuffer(base64.b64decode(encoded_data), np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({'error': 'Failed to decode image'}), 400

        # Process frame to get attention score
        score, metrics = get_attention_score(frame)

        # Log to database
        new_log = AttentionLog(attention_score=score, context=context)
        db.session.add(new_log)
        db.session.commit()

        return jsonify({
            'success': True,
            'attention_score': score,
            'metrics': metrics
        })

    except Exception as e:
        print(f"Error processing frame: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/logs', methods=['GET'])
def get_logs():
    logs = AttentionLog.query.order_by(AttentionLog.timestamp.desc()).limit(100).all()
    return jsonify([
        {
            'id': log.id,
            'timestamp': log.timestamp.isoformat(),
            'attention_score': log.attention_score,
            'context': log.context
        } for log in logs
    ])

if __name__ == '__main__':
    app.run(debug=True, port=5000)
