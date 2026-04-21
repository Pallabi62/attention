from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class AttentionLog(db.Model):
    __tablename__ = 'attention_logs'

    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    attention_score = db.Column(db.Float, nullable=False)
    context = db.Column(db.String(50), nullable=True) # e.g., 'reading', 'meeting'

    def __repr__(self):
        return f'<AttentionLog {self.id} - {self.attention_score} at {self.timestamp}>'
