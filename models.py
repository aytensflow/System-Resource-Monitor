_content = """from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class AlertHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    metric = db.Column(db.String(50), nullable=False)
    threshold_value = db.Column(db.Float, nullable=False)
    current_value = db.Column(db.Float, nullable=False)
    level = db.Column(db.String(10), nullable=False) # 'warning' or 'critical'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    is_cleared = db.Column(db.Boolean, default=False)

    def __repr__(self):
        return f"<Alert {self.metric} - {self.level}>"

class Configuration(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    metric = db.Column(db.String(50), unique=True, nullable=False)
    warning_threshold = db.Column(db.Float, default=80.0)
    critical_threshold = db.Column(db.Float, default=90.0)

    def __repr__(self):
        return f"<Config {self.metric}>"

def init_db(app):
    with app.app_context():
        db.create_all()

def get_default_config():
    return [
        Configuration(metric='cpu_usage', warning_threshold=80.0, critical_threshold=90.0),
        Configuration(metric='memory_usage', warning_threshold=75.0, critical_threshold=90.0),
        Configuration(metric='disk_usage', warning_threshold=85.0, critical_threshold=95.0),
        Configuration(metric='temp_core', warning_threshold=70.0, critical_threshold=80.0),
        Configuration(metric='processes_count', warning_threshold=300.0, critical_threshold=500.0),
    ]

def seed_config(app):
    with app.app_context():
        if Configuration.query.count() == 0:
            for config in get_default_config():
                db.session.add(config)
            db.session.commit()
"""
