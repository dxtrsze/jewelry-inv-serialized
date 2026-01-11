"""
Application factory for the jewelry inventory monitoring application.
"""
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
import os


# Create SQLAlchemy base class
class Base(DeclarativeBase):
    pass


# Initialize SQLAlchemy
db = SQLAlchemy(model_class=Base)


def create_app(config_class=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)

    # Load configuration
    if config_class is None:
        from config import Config
        app.config.from_object(Config)
    else:
        app.config.from_object(config_class)

    # Initialize the database
    db.init_app(app)

    # Register custom Jinja filters
    register_filters(app)

    # Register blueprints
    register_blueprints(app)

    # Register CLI commands
    register_cli(app)

    # Register routes
    @app.route('/')
    def index():
        """Dashboard with statistics."""
        from app.models import Inventory, Sales, InventoryTransfer
        from sqlalchemy import func

        # Total items and value
        total_items = Inventory.query.count()
        total_value = db.session.query(func.sum(Inventory.price)).scalar() or 0
        in_stock = Inventory.query.filter_by(status='In Stock').count()

        # Total sales
        total_sales = db.session.query(func.sum(Sales.total_sales)).filter_by(status='Completed').scalar() or 0

        # Items by location
        by_location = db.session.query(
            Inventory.location,
            func.count(Inventory.id).label('count'),
            func.sum(Inventory.price).label('value')
        ).group_by(Inventory.location).all()

        # Items by category
        by_category = db.session.query(
            Inventory.category,
            func.count(Inventory.id).label('count'),
            func.sum(Inventory.price).label('value')
        ).group_by(Inventory.category).all()

        # Recent sales (last 10)
        recent_sales = Sales.query.order_by(Sales.created_at.desc()).limit(10).all()

        # Recent transfers (last 10)
        recent_transfers = InventoryTransfer.query.order_by(InventoryTransfer.transfer_date.desc()).limit(10).all()

        stats = {
            'total_items': total_items,
            'total_value': total_value,
            'in_stock': in_stock,
            'total_sales': total_sales,
            'by_location': [{'location': loc[0], 'count': loc[1], 'value': loc[2]} for loc in by_location],
            'by_category': [{'category': cat[0], 'count': cat[1], 'value': cat[2]} for cat in by_category],
            'recent_sales': recent_sales,
            'recent_transfers': recent_transfers
        }

        return render_template('dashboard.html', stats=stats)

    return app


def register_filters(app):
    """Register custom Jinja filters."""

    @app.template_filter('currency')
    def currency_filter(value):
        """Format a value as currency."""
        if value is None:
            return 'Php 0.00'
        return 'Php {:,.2f}'.format(value)

    @app.template_filter('date_format')
    def date_format_filter(value, format='%Y-%m-%d'):
        """Format a date value."""
        if value is None:
            return ''
        if hasattr(value, 'strftime'):
            return value.strftime(format)
        return str(value)


def register_blueprints(app):
    """Register Flask blueprints."""
    from app.routes import inventory_bp, sales_bp, transfer_bp

    app.register_blueprint(inventory_bp, url_prefix='/inventory')
    app.register_blueprint(sales_bp, url_prefix='/sales')
    app.register_blueprint(transfer_bp, url_prefix='/transfer')


def register_cli(app):
    """Register CLI commands."""

    @app.cli.command()
    def init_db():
        """Initialize the database."""
        from app.models import Inventory, Sales, SalesDetails, InventoryTransfer

        print('Creating database tables...')
        db.create_all()
        print('Database tables created successfully!')

    @app.cli.command()
    def seed_data():
        """Seed the database with sample data."""
        from app.models import Inventory
        from datetime import date

        print('Seeding database with sample data...')

        # Check if data already exists
        if Inventory.query.count() > 0:
            print('Database already contains data. Skipping seed.')
            return

        # Create sample inventory items
        sample_items = [
            Inventory(
                serial_number='SN001',
                sku='SKU001',
                category='Necklace',
                type='Gold',
                acquired_date=date(2025, 1, 1),
                price=150.00,
                description='Gold chain necklace',
                location='Store A',
                status='In Stock'
            ),
            Inventory(
                serial_number='SN002',
                sku='SKU002',
                category='Bracelet',
                type='Silver',
                acquired_date=date(2025, 1, 2),
                price=75.50,
                description='Silver bracelet',
                location='Store A',
                status='In Stock'
            ),
            Inventory(
                serial_number='SN003',
                sku='SKU003',
                category='Ring',
                type='Gold',
                acquired_date=date(2025, 1, 3),
                price=299.99,
                description='Gold diamond ring',
                location='Store B',
                status='In Stock'
            ),
            Inventory(
                serial_number='SN004',
                sku='SKU004',
                category='Earrings',
                type='Silver',
                acquired_date=date(2025, 1, 4),
                price=45.00,
                description='Silver hoop earrings',
                location='Store B',
                status='In Stock'
            ),
        ]

        for item in sample_items:
            db.session.add(item)

        db.session.commit()
        print(f'Successfully added {len(sample_items)} sample items!')

    @app.cli.command()
    def reset_db():
        """Reset the database (drop all tables and recreate)."""
        print('Dropping all tables...')
        db.drop_all()
        print('Creating tables...')
        db.create_all()
        print('Database reset successfully!')
