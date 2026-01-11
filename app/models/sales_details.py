"""
SalesDetails model.
"""
from app import db


class SalesDetails(db.Model):
    """SalesDetails model for line items in sales transactions."""
    __tablename__ = 'sales_details'

    id = db.Column(db.Integer, primary_key=True)
    sales_id = db.Column(db.Integer, db.ForeignKey('sales.id'), nullable=False, index=True)
    sku = db.Column(db.String(50), nullable=False)
    serial_number = db.Column(db.String(50), db.ForeignKey('inventory.serial_number'),
                             nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(20), default='Sold', nullable=False)

    # Relationship to inventory
    inventory = db.relationship('Inventory', backref='sales_details',
                               foreign_keys=[serial_number])

    def __repr__(self):
        return f'<SalesDetails {self.serial_number} - {self.status}>'

    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'sales_id': self.sales_id,
            'sku': self.sku,
            'serial_number': self.serial_number,
            'amount': float(self.amount) if self.amount else 0,
            'status': self.status
        }
