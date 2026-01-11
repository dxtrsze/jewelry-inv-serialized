"""
Routes initialization - Import and expose blueprints.
"""
from app.routes.inventory import inventory_bp
from app.routes.sales import sales_bp
from app.routes.transfer import transfer_bp

__all__ = ['inventory_bp', 'sales_bp', 'transfer_bp']
