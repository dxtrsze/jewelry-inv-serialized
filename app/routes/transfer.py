"""
Transfer blueprint - Routes for inventory transfers.
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app import db
from app.models import Inventory, InventoryTransfer
from datetime import datetime


transfer_bp = Blueprint('transfer_bp', __name__)


@transfer_bp.route('/')
def transfer():
    """Transfer interface with barcode input."""
    return render_template('transfer/transfer.html')


@transfer_bp.route('/history')
def history():
    """Transfer history with filters."""
    # Get filter parameters
    from_location = request.args.get('from_location', '')
    to_location = request.args.get('to_location', '')

    # Build query
    query = InventoryTransfer.query

    if from_location:
        query = query.filter_by(from_location=from_location)
    if to_location:
        query = query.filter_by(to_location=to_location)

    # Order by transfer date desc
    transfers = query.order_by(InventoryTransfer.transfer_date.desc()).all()

    # Get unique locations
    from_locations = db.session.query(InventoryTransfer.from_location).distinct().all()
    to_locations = db.session.query(InventoryTransfer.to_location).distinct().all()

    return render_template('transfer/history.html',
                         transfers=transfers,
                         from_locations=[l[0] for l in from_locations],
                         to_locations=[l[0] for l in to_locations],
                         selected_from=from_location,
                         selected_to=to_location)


@transfer_bp.route('/api/execute', methods=['POST'])
def api_execute():
    """API to perform transfer (AJAX)."""
    data = request.get_json()
    serial_number = data.get('serial_number', '').strip()
    from_location = data.get('from_location', '').strip()
    to_location = data.get('to_location', '').strip()
    notes = data.get('notes', '').strip()

    if not serial_number or not from_location or not to_location:
        return jsonify({'success': False, 'error': 'All fields required'}), 400

    try:
        # Get inventory item and lock the row
        item = db.session.query(Inventory)\
            .filter_by(serial_number=serial_number)\
            .with_for_update()\
            .first()

        if not item:
            return jsonify({'success': False, 'error': f'Item {serial_number} not found'}), 404

        if item.status == 'Sold':
            return jsonify({'success': False, 'error': 'Cannot transfer sold items'}), 400

        if item.location != from_location:
            return jsonify({'success': False,
                          'error': f'Item not at {from_location} (currently at {item.location})'}), 400

        if from_location == to_location:
            return jsonify({'success': False,
                          'error': 'Source and destination locations cannot be the same'}), 400

        # Update location
        old_location = item.location
        item.location = to_location
        item.updated_date = datetime.utcnow()

        # Create transfer record
        transfer = InventoryTransfer(
            serial_number=serial_number,
            from_location=old_location,
            to_location=to_location,
            transfer_date=datetime.utcnow(),
            notes=notes if notes else None
        )
        db.session.add(transfer)

        db.session.commit()

        return jsonify({
            'success': True,
            'message': f'Transfer successful: {serial_number} from {old_location} to {to_location}'
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@transfer_bp.route('/api/validate')
def api_validate():
    """API to validate transfer eligibility."""
    serial_number = request.args.get('serial', '').strip()
    from_location = request.args.get('from_location', '').strip()
    to_location = request.args.get('to_location', '').strip()

    if not serial_number:
        return jsonify({'valid': False, 'error': 'Serial number required'}), 400

    item = Inventory.query.filter_by(serial_number=serial_number).first()

    if not item:
        return jsonify({'valid': False, 'error': 'Item not found'}), 404

    if item.status == 'Sold':
        return jsonify({'valid': False, 'error': 'Cannot transfer sold items'}), 400

    if from_location and item.location != from_location:
        return jsonify({'valid': False,
                       'error': f'Item not at {from_location} (currently at {item.location})'}), 400

    return jsonify({
        'valid': True,
        'serial_number': item.serial_number,
        'sku': item.sku,
        'category': item.category,
        'type': item.type,
        'location': item.location,
        'status': item.status
    })
