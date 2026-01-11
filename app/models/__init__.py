"""
Database models initialization.
"""
from app import db

# Import all models so they're registered with SQLAlchemy
from app.models.inventory import Inventory, InventoryTransfer
from app.models.sales import Sales
from app.models.sales_details import SalesDetails

__all__ = ['db', 'Inventory', 'InventoryTransfer', 'Sales', 'SalesDetails']
