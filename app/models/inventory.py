"""
Inventory and InventoryTransfer models.
"""
from datetime import datetime
from sqlalchemy import Index, UniqueConstraint
from app import db


class Inventory(db.Model):
    """Inventory model for tracking jewelry items."""
    __tablename__ = 'inventory'

    id = db.Column(db.Integer, primary_key=True)
    serial_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    sku = db.Column(db.String(50), nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False, index=True)
    type = db.Column(db.String(50), nullable=False)
    acquired_date = db.Column(db.Date, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(50), nullable=False, index=True)
    status = db.Column(db.String(20), default='In Stock', nullable=False, index=True)
    updated_date = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Composite indexes for common queries
    __table_args__ = (
        Index('idx_inventory_location_status', 'location', 'status'),
        Index('idx_inventory_category_type', 'category', 'type'),
    )

    # Relationship to transfers
    transfers = db.relationship('InventoryTransfer', backref='inventory', lazy='dynamic',
                               foreign_keys='InventoryTransfer.serial_number')

    def __repr__(self):
        return f'<Inventory {self.serial_number} - {self.sku}>'

    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'serial_number': self.serial_number,
            'sku': self.sku,
            'category': self.category,
            'type': self.type,
            'acquired_date': self.acquired_date.isoformat() if self.acquired_date else None,
            'price': float(self.price) if self.price else 0,
            'description': self.description,
            'location': self.location,
            'status': self.status,
            'updated_date': self.updated_date.isoformat() if self.updated_date else None
        }


class InventoryTransfer(db.Model):
    """Model for tracking inventory transfer history (audit trail)."""
    __tablename__ = 'inventory_transfer'

    id = db.Column(db.Integer, primary_key=True)
    serial_number = db.Column(db.String(50), db.ForeignKey('inventory.serial_number'),
                             nullable=False, index=True)
    from_location = db.Column(db.String(50), nullable=False)
    to_location = db.Column(db.String(50), nullable=False)
    transfer_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    notes = db.Column(db.Text, nullable=True)

    def __repr__(self):
        return f'<InventoryTransfer {self.serial_number} from {self.from_location} to {self.to_location}>'

    def to_dict(self):
        """Convert to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'serial_number': self.serial_number,
            'from_location': self.from_location,
            'to_location': self.to_location,
            'transfer_date': self.transfer_date.isoformat(),
            'notes': self.notes
        }
