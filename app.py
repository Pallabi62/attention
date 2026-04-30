import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, AttentionData
import ml_logic

app = Flask(__name__)
CORS(app)

# Configure PostgreSQL connection
# Make sure to set DATABASE_URL in the environment.
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///local_fallback.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Create tables if they don't exist
with app.app_context():
    db.create_all()

from flask import render_template

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/attention', methods=['POST'])
def receive_attention_data():
    try:
        data = request.json
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        gaze_x = data.get('gaze_x')
        gaze_y = data.get('gaze_y')
        context = data.get('context', 'default')

        if gaze_x is None or gaze_y is None:
            return jsonify({'error': 'gaze_x and gaze_y are required'}), 400

        # Predict attention score
        score = ml_logic.predict_attention(gaze_x, gaze_y, context)

        # Save to database
        new_entry = AttentionData(
            gaze_x=gaze_x,
            gaze_y=gaze_y,
            attention_score=score,
            context=context
        )
        db.session.add(new_entry)
        db.session.commit()

        return jsonify({'message': 'Data received and processed', 'attention_score': score}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export', methods=['GET'])
def export_data():
    try:
        # Fetch all records
        records = AttentionData.query.all()
        # Return as JSON for Power BI
        return jsonify([record.to_dict() for record in records]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
