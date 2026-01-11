"""
Inventory blueprint - Routes for inventory management.
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db
from app.models import Inventory, InventoryTransfer
from datetime import datetime
from decimal import Decimal, InvalidOperation
import csv
from io import StringIO


inventory_bp = Blueprint('inventory_bp', __name__)


@inventory_bp.route('/')
def list_inventory():
    """List inventory with pagination and filters."""
    # Get filter parameters
    location = request.args.get('location', '')
    status = request.args.get('status', '')
    category = request.args.get('category', '')
    sku_search = request.args.get('sku', '')

    # Build query
    query = Inventory.query

    if location:
        query = query.filter_by(location=location)
    if status:
        query = query.filter_by(status=status)
    if category:
        query = query.filter_by(category=category)
    if sku_search:
        query = query.filter(Inventory.sku.like(f'%{sku_search}%'))

    # Order by updated date desc
    inventory_items = query.order_by(Inventory.updated_date.desc()).all()

    # Get unique values for filters
    locations = db.session.query(Inventory.location).distinct().all()
    categories = db.session.query(Inventory.category).distinct().all()

    return render_template('inventory/list.html',
                         inventory=inventory_items,
                         locations=[l[0] for l in locations],
                         categories=[c[0] for c in categories],
                         selected_location=location,
                         selected_status=status,
                         selected_category=category,
                         sku_search=sku_search)


@inventory_bp.route('/add', methods=['GET', 'POST'])
def add_inventory():
    """Add a single inventory item."""
    if request.method == 'POST':
        try:
            # Create new inventory item
            item = Inventory(
                serial_number=request.form['serial_number'].strip(),
                sku=request.form['sku'].strip(),
                category=request.form['category'].strip(),
                type=request.form['type'].strip(),
                acquired_date=datetime.strptime(request.form['acquired_date'], '%Y-%m-%d').date(),
                price=Decimal(request.form['price']),
                description=request.form.get('description', '').strip(),
                location=request.form['location'].strip(),
                status='In Stock'
            )

            db.session.add(item)
            db.session.commit()

            flash(f'Inventory item {item.serial_number} added successfully!', 'success')
            return redirect(url_for('inventory_bp.list_inventory'))

        except Exception as e:
            db.session.rollback()
            flash(f'Error adding item: {str(e)}', 'error')

    return render_template('inventory/add.html')


@inventory_bp.route('/<serial_number>')
def view_inventory(serial_number):
    """View inventory item details with transfer history."""
    item = Inventory.query.filter_by(serial_number=serial_number).first_or_404()

    # Get transfer history
    transfers = InventoryTransfer.query.filter_by(serial_number=serial_number)\
        .order_by(InventoryTransfer.transfer_date.desc()).all()

    return render_template('inventory/detail.html', item=item, transfers=transfers)


@inventory_bp.route('/upload-csv', methods=['GET', 'POST'])
def upload_csv():
    """CSV bulk upload interface."""
    if request.method == 'POST':
        # Check if file is present
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)

        file = request.files['file']

        # Check if filename is empty
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)

        # Validate file
        from config import Config
        if file and Config.allowed_file(file.filename):
            success, message = process_csv_upload(file)

            if success:
                flash(message, 'success')
            else:
                flash(message, 'error')

            return redirect(url_for('inventory_bp.list_inventory'))

        flash('Invalid file type. Only CSV files are allowed.', 'error')
        return redirect(request.url)

    return render_template('inventory/upload_csv.html')


@inventory_bp.route('/api/lookup')
def api_lookup():
    """API endpoint for barcode lookups (AJAX)."""
    serial_number = request.args.get('serial', '').strip()

    if not serial_number:
        return jsonify({'valid': False, 'error': 'Serial number required'}), 400

    item = Inventory.query.filter_by(serial_number=serial_number).first()

    if item:
        return jsonify({
            'valid': True,
            'serial_number': item.serial_number,
            'sku': item.sku,
            'category': item.category,
            'type': item.type,
            'price': float(item.price),
            'location': item.location,
            'status': item.status
        })
    else:
        return jsonify({'valid': False, 'error': 'Item not found'}), 404


@inventory_bp.route('/api/validate')
def api_validate():
    """API endpoint to validate serial number uniqueness."""
    serial_number = request.args.get('serial', '').strip()

    if not serial_number:
        return jsonify({'valid': False, 'exists': False})

    item = Inventory.query.filter_by(serial_number=serial_number).first()
    exists = item is not None

    return jsonify({'valid': True, 'exists': exists})


# Helper functions
def process_csv_upload(file):
    """Process CSV file with proper error handling and validation."""
    try:
        # Read CSV file
        csv_file = StringIO(file.read().decode('utf-8'))
        reader = csv.DictReader(csv_file)

        # Validate headers
        required_headers = ['serial_number', 'sku', 'category', 'type',
                          'acquired_date', 'price', 'location']
        if not all(h in reader.fieldnames for h in required_headers):
            return False, "Missing required columns"

        # Validate and collect rows
        items = []
        errors = []

        for row_num, row in enumerate(reader, start=2):
            # Validate each row
            error = validate_csv_row(row)
            if error:
                errors.append(f"Line {row_num}: {error}")
                continue

            # Transform data types
            try:
                row['price'] = Decimal(row['price'])
                row['acquired_date'] = datetime.strptime(row['acquired_date'], '%Y-%m-%d').date()
                row['description'] = row.get('description', '').strip()
                row['status'] = 'In Stock'

                items.append(row)
            except (ValueError, InvalidOperation) as e:
                errors.append(f"Line {row_num}: Invalid data format - {str(e)}")
                continue

        if errors:
            return False, "\n".join(errors[:10])  # Show first 10 errors

        # Bulk insert with transaction
        for item_data in items:
            item = Inventory(**item_data)
            db.session.add(item)

        db.session.commit()

        return True, f"Imported {len(items)} items"

    except Exception as e:
        db.session.rollback()
        return False, f"Import failed: {str(e)}"


def validate_csv_row(row):
    """Validate a single CSV row."""
    # Check required fields
    required_fields = ['serial_number', 'sku', 'category', 'type',
                      'acquired_date', 'price', 'location']
    for field in required_fields:
        if not row.get(field) or row[field].strip() == '':
            return f"Missing required field: {field}"

    # Validate serial number format
    serial = row['serial_number'].strip()
    if len(serial) > 50:
        return "Serial number exceeds maximum length (50 chars)"

    # Check for duplicate in database
    if Inventory.query.filter_by(serial_number=serial).first():
        return f"Serial number '{serial}' already exists"

    # Validate price is positive
    try:
        price = Decimal(row['price'])
        if price <= 0:
            return "Price must be positive"
    except (ValueError, InvalidOperation):
        return "Invalid price format"

    # Validate date format
    try:
        from datetime import date
        acquired_date = datetime.strptime(row['acquired_date'], '%Y-%m-%d').date()
        if acquired_date > date.today():
            return "Acquired date cannot be in the future"
    except ValueError:
        return "Invalid date format (use YYYY-MM-DD)"

    return None
