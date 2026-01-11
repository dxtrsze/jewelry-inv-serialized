"""
Sales blueprint - Routes for sales management.
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session
from app import db
from app.models import Sales, SalesDetails, Inventory
from datetime import datetime, date
from decimal import Decimal
import uuid
from sqlalchemy.exc import IntegrityError


sales_bp = Blueprint('sales_bp', __name__)


@sales_bp.route('/')
def list_sales():
    """List sales with filters."""
    # Get filter parameters
    status = request.args.get('status', '')
    customer = request.args.get('customer', '')

    # Build query
    query = Sales.query

    if status:
        query = query.filter_by(status=status)
    if customer:
        query = query.filter(Sales.customer_name.like(f'%{customer}%'))

    # Order by created date desc
    sales = query.order_by(Sales.created_at.desc()).all()

    return render_template('sales/list.html',
                         sales=sales,
                         selected_status=status,
                         customer_search=customer)


@sales_bp.route('/new')
def new_sale():
    """New sale interface with scanning."""
    # Initialize cart if not exists
    if 'cart' not in session:
        session['cart'] = []

    cart = session.get('cart', [])

    return render_template('sales/new.html', cart=cart)


@sales_bp.route('/<tnx_number>')
def view_sale(tnx_number):
    """View sale details."""
    sale = Sales.query.filter_by(tnx_number=tnx_number).first_or_404()

    # Get sales details
    details = SalesDetails.query.filter_by(sales_id=sale.id).all()

    return render_template('sales/detail.html', sale=sale, details=details)


@sales_bp.route('/api/add-item', methods=['POST'])
def api_add_item():
    """API to add item to current sale (AJAX)."""
    data = request.get_json()
    serial_number = data.get('serial_number', '').strip()

    if not serial_number:
        return jsonify({'success': False, 'error': 'Serial number required'}), 400

    # Get inventory item
    item = Inventory.query.filter_by(serial_number=serial_number).first()

    if not item:
        return jsonify({'success': False, 'error': 'Item not found'}), 404

    if item.status == 'Sold':
        return jsonify({'success': False, 'error': 'Item already sold'}), 400

    # Add to cart
    if 'cart' not in session:
        session['cart'] = []

    cart = session.get('cart', [])

    # Check if item already in cart
    for cart_item in cart:
        if cart_item['serial_number'] == serial_number:
            return jsonify({'success': False, 'error': 'Item already in cart'}), 400

    # Add item to cart
    cart.append({
        'serial_number': item.serial_number,
        'sku': item.sku,
        'category': item.category,
        'type': item.type,
        'price': float(item.price)
    })

    session['cart'] = cart

    # Calculate total
    total = sum(item['price'] for item in cart)

    return jsonify({
        'success': True,
        'cart': cart,
        'total': total,
        'count': len(cart)
    })


@sales_bp.route('/api/remove-item', methods=['POST'])
def api_remove_item():
    """API to remove item from cart (AJAX)."""
    data = request.get_json()
    serial_number = data.get('serial_number', '').strip()

    if 'cart' not in session:
        return jsonify({'success': False, 'error': 'Cart is empty'}), 400

    cart = session.get('cart', [])

    # Remove item from cart
    cart = [item for item in cart if item['serial_number'] != serial_number]

    session['cart'] = cart

    # Calculate total
    total = sum(item['price'] for item in cart)

    return jsonify({
        'success': True,
        'cart': cart,
        'total': total,
        'count': len(cart)
    })


@sales_bp.route('/api/complete', methods=['POST'])
def api_complete_sale():
    """API to complete sale transaction."""
    data = request.get_json()
    customer_name = data.get('customer_name', '').strip()

    if 'cart' not in session or not session['cart']:
        return jsonify({'success': False, 'error': 'Cart is empty'}), 400

    cart = session.get('cart', [])

    try:
        # Generate transaction number
        tnx_number = f"TXN-{uuid.uuid4().hex[:8].upper()}"

        # Create sale
        sale = Sales(
            tnx_number=tnx_number,
            customer_name=customer_name if customer_name else None,
            sold_date=date.today(),
            status='Completed',
            total_sales=sum(Decimal(str(item['price'])) for item in cart)
        )

        db.session.add(sale)
        db.session.flush()  # Get the sale ID

        # Add sales details and update inventory
        for cart_item in cart:
            # Create sales detail
            detail = SalesDetails(
                sales_id=sale.id,
                sku=cart_item['sku'],
                serial_number=cart_item['serial_number'],
                amount=Decimal(str(cart_item['price'])),
                status='Sold'
            )
            db.session.add(detail)

            # Update inventory status
            inventory_item = Inventory.query.filter_by(
                serial_number=cart_item['serial_number']
            ).first()
            if inventory_item:
                inventory_item.status = 'Sold'

        db.session.commit()

        # Clear cart
        session.pop('cart', None)

        return jsonify({
            'success': True,
            'tnx_number': tnx_number,
            'total': float(sale.total_sales)
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500


@sales_bp.route('/api/return-item', methods=['POST'])
def api_return_item():
    """API to handle item returns."""
    data = request.get_json()
    detail_id = data.get('detail_id')

    if not detail_id:
        return jsonify({'success': False, 'error': 'Detail ID required'}), 400

    try:
        # Get sales detail
        detail = SalesDetails.query.get(detail_id)

        if not detail:
            return jsonify({'success': False, 'error': 'Sales detail not found'}), 404

        if detail.status == 'Returned':
            return jsonify({'success': False, 'error': 'Item already returned'}), 400

        # Update detail status
        detail.status = 'Returned'

        # Update inventory status back to In Stock
        inventory_item = Inventory.query.filter_by(
            serial_number=detail.serial_number
        ).first()
        if inventory_item:
            inventory_item.status = 'In Stock'

        db.session.commit()

        return jsonify({'success': True, 'message': 'Item returned successfully'})

    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': str(e)}), 500
