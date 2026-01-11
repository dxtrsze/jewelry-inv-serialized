"""
Sales model.
"""
from datetime import datetime
from sqlalchemy import Index
from app import db


class Sales(db.Model):
    """Sales model for tracking sales transactions."""
    __tablename__ = 'sales'

    id = db.Column(db.Integer, primary_key=True)
    tnx_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    customer_name = db.Column(db.String(100), nullable=True)
    sold_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='Pending', nullable=False, index=True)
    total_sales = db.Column(db.Numeric(10, 2), default=0, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationship to sales details
    details = db.relationship('SalesDetails', backref='sales', lazy='dynamic',
                             cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Sales {self.tnx_number} - {self.status}>'

    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'tnx_number': self.tnx_number,
            'customer_name': self.customer_name,
            'sold_date': self.sold_date.isoformat() if self.sold_date else None,
            'status': self.status,
            'total_sales': float(self.total_sales) if self.total_sales else 0,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
