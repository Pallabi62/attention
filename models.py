from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class AttentionData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    gaze_x = db.Column(db.Float, nullable=False)
    gaze_y = db.Column(db.Float, nullable=False)
    attention_score = db.Column(db.Float, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'gaze_x': self.gaze_x,
            'gaze_y': self.gaze_y,
            'attention_score': self.attention_score
        }
