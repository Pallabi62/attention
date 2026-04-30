from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class AttentionData(db.Model):
    __tablename__ = 'attention_data'
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    gaze_x = db.Column(db.Float, nullable=False)
    gaze_y = db.Column(db.Float, nullable=False)
    attention_score = db.Column(db.Float, nullable=False)
    context = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'gaze_x': self.gaze_x,
            'gaze_y': self.gaze_y,
            'attention_score': self.attention_score,
            'context': self.context
        }
