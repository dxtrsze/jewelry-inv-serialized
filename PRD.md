# Flask + SQLite Inventory Monitoring Application - Implementation Plan

## Overview
Build a Flask + SQLite inventory monitoring application for serialized jewelry inventory with barcode scanning support, CSV import, store transfers, and sales tracking.

**Requirements Summary:**
- Use serial numbers for unique item tracking
- Support USB/HID barcode scanners (keyboard input)
- Implement full CRUD for: inventory, transfers, sales, and returns
- Follow the PRD structure exactly

---

## Database Models

### 1. Inventory (`app/models/inventory.py`)
| Field | Type | Constraints |
|-------|------|-------------|
| id | Integer | Primary Key |
| serial_number | String(50) | Unique, Indexed, Required |
| sku | String(50) | Indexed, Required |
| category | String(50) | Required |
| type | String(50) | Required |
| acquired_date | Date | Required |
| price | Numeric(10,2) | Required |
| description | Text | Optional |
| location | String(50) | Indexed (Store), Required |
| status | String(20) | Default: 'In Stock' |
| updated_date | DateTime | Auto-update |

### 2. Sales (`app/models/sales.py`)
| Field | Type | Constraints |
|-------|------|-------------|
| id | Integer | Primary Key |
| tnx_number | String(50) | Unique, Indexed, Required |
| customer_name | String(100) | Optional |
| sold_date | Date | Optional |
| status | String(20) | Default: 'Pending' |
| total_sales | Numeric(10,2) | Default: 0 |
| created_at | DateTime | Auto-now |

### 3. SalesDetails (`app/models/sales_details.py`)
| Field | Type | Constraints |
|-------|------|-------------|
| id | Integer | Primary Key |
| sales_id | Integer | FK to sales.id |
| sku | String(50) | Required |
| serial_number | String(50) | FK to inventory |
| amount | Numeric(10,2) | Required |
| status | String(20) | Default: 'Sold' |

### 4. InventoryTransfer (`app/models/inventory.py`)
| Field | Type | Constraints |
|-------|------|-------------|
| id | Integer | Primary Key |
| serial_number | String(50) | FK to inventory |
| from_location | String(50) | Required |
| to_location | String(50) | Required |
| transfer_date | DateTime | Auto-now |
| notes | Text | Optional |

---

## Implementation Order

### Phase 1: Foundation
1. Create project structure and initialize UV
2. Set up `config.py` - Configuration classes
3. Create `app/__init__.py` - Application factory with:
   - SQLAlchemy initialization
   - Blueprint registration
   - Custom Jinja filters (currency)
   - CLI commands (init-db, seed-data)
4. Create `run.py` - Entry point
5. Create all database models
6. Create `app/templates/base.html` - Bootstrap 5 base template

### Phase 2: Inventory Management
1. Create `app/routes/inventory.py` - Inventory blueprint with routes:
   - `GET/POST /inventory/add` - Add single item
   - `GET /inventory/` - List with pagination and filters
   - `GET /inventory/<serial_number>` - Detail view with transfer history
   - `GET/POST /inventory/upload-csv` - CSV bulk upload
   - `GET /inventory/api/lookup` - Barcode lookup API
2. Create inventory templates (list, add, detail, upload_csv)
3. Create `app/static/js/scanner.js` - Barcode scanner detection

### Phase 3: CSV Upload
1. Implement CSV parsing with Python `csv.DictReader`
2. Add validation: required columns, data types, duplicate serial numbers
3. Implement bulk insert with transaction rollback on error
4. Create `sample.csv` with expected format
5. Add detailed error reporting with line numbers

### Phase 4: Sales Management
1. Create `app/routes/sales.py` - Sales blueprint with routes:
   - `GET /sales/new` - New sale interface with scanning
   - `GET /sales/` - Sales history with filters
   - `GET /sales/<tnx_number>` - Sale detail view
   - `POST /sales/api/add-item` - AJAX add to cart
   - `POST /sales/api/remove-item` - AJAX remove from cart
   - `POST /sales/api/complete` - Complete transaction
   - `POST /sales/api/return-item` - Handle returns
2. Create sales templates (list, new, detail)
3. Implement session-based cart management

### Phase 5: Transfers
1. Create `app/routes/transfer.py` - Transfer blueprint with routes:
   - `GET /transfer/` - Transfer interface
   - `GET /transfer/history` - Transfer history
   - `POST /transfer/api/execute` - Perform transfer
   - `POST /transfer/api/validate` - Validate eligibility
2. Create transfer templates (transfer, history)
3. Implement validation: same location check, sold status check

### Phase 6: Dashboard
1. Create `app/templates/dashboard.html`
2. Calculate statistics: total inventory, value, by location
3. Display recent sales and transfers

### Phase 7: JavaScript Enhancements
1. Complete `app/static/js/scanner.js` with timing-based detection
2. Create `app/static/js/main.js` - AJAX helpers, toast notifications

---

## Key Design Decisions

### Barcode Scanner Detection (USB/HID)
**Algorithm**: Detect rapid keyboard input (< 50ms between keystrokes) followed by Enter key

```javascript
// Track keystroke timing
const SCANNER_THRESHOLD = 50; // ms

// On Enter key press:
// 1. Calculate average time between keystrokes
// 2. If avg < 50ms AND keystrokes > 3 → scanner detected
// 3. Auto-submit form
```

### CSV Upload Format
```csv
serial_number,sku,category,type,acquired_date,price,description,location
SN001,SKU001,Necklace,Gold,2025-01-01,150.00,Gold chain,Store A
SN002,SKU002,Bracelet,Silver,2025-01-02,75.50,Silver band,Store B
```

**Validation**: Check all rows before any database changes, report errors with line numbers

### Transaction Management
Use database transactions for:
- CSV imports (all-or-nothing)
- Sale completion (update Sales, SalesDetails, Inventory atomically)
- Transfer execution (update Inventory and create InventoryTransfer)
- Return processing (update SalesDetails and Inventory)

---

## Critical Files to Create

| File Path | Purpose |
|-----------|---------|
| `pyproject.toml` | UV project configuration |
| `config.py` | Application configuration |
| `run.py` | Application entry point |
| `app/__init__.py` | Application factory, DB init, CLI commands |
| `app/models/__init__.py` | SQLAlchemy initialization |
| `app/models/inventory.py` | Inventory, InventoryTransfer models |
| `app/models/sales.py` | Sales model |
| `app/models/sales_details.py` | SalesDetails model |
| `app/routes/inventory.py` | Inventory routes with CSV upload |
| `app/routes/sales.py` | Sales routes with cart management |
| `app/routes/transfer.py` | Transfer routes |
| `app/templates/base.html` | Base template with Bootstrap 5 |
| `app/templates/inventory/*.html` | Inventory views |
| `app/templates/sales/*.html` | Sales views |
| `app/templates/transfer/*.html` | Transfer views |
| `app/static/js/scanner.js` | Barcode scanner detection |
| `app/static/js/main.js` | AJAX helpers and utilities |
| `sample.csv` | Sample inventory CSV format |

---

## Verification Steps

1. **Initialize the application**:
   ```bash
   uv sync
   flask --app run init-db
   python run.py
   ```

2. **Test Inventory CRUD**:
   - Add single item via form
   - Upload CSV with multiple items
   - View inventory list with filters
   - View item detail with transfer history

3. **Test Sales Workflow**:
   - Create new sale by scanning items
   - Complete sale (verify inventory status changes to 'Sold')
   - View sale details
   - Process item return (verify inventory status back to 'In Stock')

4. **Test Transfers**:
   - Transfer item between stores
   - Verify location update
   - View transfer history

5. **Test Barcode Scanner**:
   - Connect USB/HID scanner
   - Scan barcode in any input field
   - Verify auto-submission works

6. **Test Dashboard**:
   - Verify statistics accuracy
   - Check recent activity displays

---

## CSV Format Documentation

### Required Columns:
- `serial_number` - Unique identifier (string, max 50 chars)
- `sku` - Stock keeping unit (string, max 50 chars)
- `category` - Item category (string, max 50 chars)
- `type` - Item type (string, max 50 chars)
- `acquired_date` - Date acquired (YYYY-MM-DD format)
- `price` - Item price (decimal, e.g., 150.00)
- `location` - Store location (string, max 50 chars)

### Optional Columns:
- `description` - Item description (free text)

### Validation Rules:
- Serial numbers must be unique within CSV and not exist in database
- Dates must be valid and not in future
- Prices must be positive numbers
- All required columns must be present

---

## Research Documentation: CSV Parsing, Flask Uploads, and Barcode Input (2025 Best Practices)

### Python CSV Parsing Best Practices (2025)

#### 1. Using `csv.DictReader` for Row-by-Row Processing
```python
import csv
from io import StringIO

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
            error = validate_row(row)
            if error:
                errors.append(f"Line {row_num}: {error}")
                continue

            # Transform data types
            try:
                row['price'] = Decimal(row['price'])
                row['acquired_date'] = datetime.strptime(row['acquired_date'], '%Y-%m-%d').date()
            except (ValueError, InvalidOperation) as e:
                errors.append(f"Line {row_num}: Invalid data format - {str(e)}")
                continue

            items.append(row)

        if errors:
            return False, "\n".join(errors)

        # Bulk insert with transaction
        db.session.bulk_insert_mappings(Inventory, items)
        db.session.commit()

        return True, f"Imported {len(items)} items"

    except Exception as e:
        db.session.rollback()
        return False, f"Import failed: {str(e)}"
```

#### 2. CSV Validation Strategies
```python
def validate_row(row):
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
        acquired_date = datetime.strptime(row['acquired_date'], '%Y-%m-%d').date()
        if acquired_date > date.today():
            return "Acquired date cannot be in the future"
    except ValueError:
        return "Invalid date format (use YYYY-MM-DD)"

    return None
```

#### 3. Performance Optimization for Large CSV Files
```python
# For files > 1000 rows, process in batches
BATCH_SIZE = 100

def process_large_csv(file):
    csv_file = StringIO(file.read().decode('utf-8'))
    reader = csv.DictReader(csv_file)

    batch = []
    total_imported = 0

    for row in reader:
        # Validate and transform row
        if is_valid(row):
            batch.append(transform_row(row))

        # Process batch when full
        if len(batch) >= BATCH_SIZE:
            db.session.bulk_insert_mappings(Inventory, batch)
            db.session.commit()
            total_imported += len(batch)
            batch = []

            # Clear session to prevent memory buildup
            db.session.expire_all()

    # Process remaining items
    if batch:
        db.session.bulk_insert_mappings(Inventory, batch)
        db.session.commit()
        total_imported += len(batch)

    return total_imported
```

---

### Flask File Upload Best Practices (2025)

#### 1. Secure File Upload Configuration
```python
# config.py
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.dirname(__file__), 'instance', 'inventory.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File upload settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    ALLOWED_EXTENSIONS = {'csv'}

    @staticmethod
    def allowed_file(filename):
        """Check if file extension is allowed."""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS
```

#### 2. Route Handler with File Upload
```python
from flask import request, flash, redirect, url_for
from werkzeug.utils import secure_filename
import os

@app.route('/inventory/upload-csv', methods=['GET', 'POST'])
def upload_csv():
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
        if file and Config.allowed_file(file.filename):
            # Secure the filename
            filename = secure_filename(file.filename)

            # Process file (no need to save to disk for CSV processing)
            success, message = process_csv_upload(file)

            if success:
                flash(message, 'success')
            else:
                flash(message, 'error')

            return redirect(url_for('inventory.list'))

        flash('Invalid file type. Only CSV files are allowed.', 'error')
        return redirect(request.url)

    return render_template('inventory/upload_csv.html')
```

#### 3. Security Considerations for File Uploads
```python
# Always use secure_filename to prevent path traversal attacks
from werkzeug.utils import secure_filename

def safe_filename(filename):
    """Generate a safe filename."""
    return secure_filename(filename)

# Validate file content (not just extension)
import magic

def validate_csv_content(file):
    """Validate that file is actually a CSV."""
    # Read first 512 bytes to check file type
    file_head = file.read(512)
    file.seek(0)  # Reset file pointer

    # Simple validation: check if it looks like CSV
    try:
        decoded = file_head.decode('utf-8')
        return ',' in decoded and '\n' in decoded
    except UnicodeDecodeError:
        return False

# Limit file size to prevent DoS attacks
@app.before_request
def check_file_size():
    """Check content length before processing."""
    content_length = request.content_length
    if content_length and content_length > app.config['MAX_CONTENT_LENGTH']:
        return "File too large", 413
```

---

### Inventory Management Best Practices (2025)

#### 1. Database Transaction Management
```python
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError

db = SQLAlchemy()

def transfer_item(serial_number, from_location, to_location):
    """Transfer item between locations with proper transaction handling."""
    try:
        # Start transaction
        with db.session.begin_nested():
            # Get item and lock the row
            item = db.session.query(Inventory)\
                .filter_by(serial_number=serial_number)\
                .with_for_update()\
                .first()

            if not item:
                raise ValueError(f"Item {serial_number} not found")

            if item.status == 'Sold':
                raise ValueError("Cannot transfer sold items")

            if item.location != from_location:
                raise ValueError(f"Item not at {from_location}")

            # Update location
            old_location = item.location
            item.location = to_location
            item.updated_date = datetime.utcnow()

            # Create transfer record
            transfer = InventoryTransfer(
                serial_number=serial_number,
                from_location=old_location,
                to_location=to_location,
                transfer_date=datetime.utcnow()
            )
            db.session.add(transfer)

        # Commit outer transaction
        db.session.commit()
        return True, "Transfer successful"

    except IntegrityError as e:
        db.session.rollback()
        return False, f"Database error: {str(e)}"
    except ValueError as e:
        db.session.rollback()
        return False, str(e)
    except Exception as e:
        db.session.rollback()
        return False, f"Transfer failed: {str(e)}"
```

#### 2. Audit Trail Implementation
```python
class InventoryTransfer(db.Model):
    """Model for tracking inventory transfer history."""
    __tablename__ = 'inventory_transfer'

    id = db.Column(db.Integer, primary_key=True)
    serial_number = db.Column(db.String(50), db.ForeignKey('inventory.serial_number'), nullable=False)
    from_location = db.Column(db.String(50), nullable=False)
    to_location = db.Column(db.String(50), nullable=False)
    transfer_date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    notes = db.Column(db.Text)
    created_by = db.Column(db.String(100))  # User who performed transfer

    # Relationship to inventory
    inventory = db.relationship('Inventory', backref='transfers')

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
```

#### 3. Query Optimization with Indexes
```python
from sqlalchemy import Index

class Inventory(db.Model):
    """Inventory model with optimized indexes."""
    __tablename__ = 'inventory'

    id = db.Column(db.Integer, primary_key=True)
    serial_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    sku = db.Column(db.String(50), nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False, index=True)
    type = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(50), nullable=False, index=True)
    status = db.Column(db.String(20), default='In Stock', index=True)

    # Composite index for common queries
    __table_args__ = (
        Index('idx_inventory_location_status', 'location', 'status'),
        Index('idx_inventory_category_type', 'category', 'type'),
    )

    @classmethod
    def search(cls, filters=None):
        """Optimized search with multiple filters."""
        query = cls.query

        if filters:
            if 'location' in filters:
                query = query.filter_by(location=filters['location'])
            if 'status' in filters:
                query = query.filter_by(status=filters['status'])
            if 'category' in filters:
                query = query.filter_by(category=filters['category'])
            if 'sku' in filters:
                query = query.filter(cls.sku.like(f"%{filters['sku']}%"))

        return query.all()
```

---

### Barcode Scanner Input Detection (JavaScript)

#### 1. USB/HID Scanner Detection Algorithm
```javascript
/**
 * Barcode Scanner Detection Class
 *
 * USB/HID barcode scanners act as keyboard devices.
 * They rapidly type characters followed by Enter key.
 * Character input typically < 50ms between keystrokes.
 * Human typing typically > 100ms between keystrokes.
 */
class BarcodeScanner {
    constructor(options = {}) {
        this.threshold = options.threshold || 50; // ms - below this is scanner
        this.minLength = options.minLength || 3;  // minimum keystrokes
        this.timeout = options.timeout || 100;    // ms - clear keystrokes after this
        this.onSubmit = options.onSubmit || null;
        this.onScan = options.onScan || null;

        this.keystrokes = [];
        this.timer = null;

        this.init();
    }

    init() {
        // Listen to keydown events on all inputs
        document.addEventListener('keydown', this.handleKeyDown.bind(this));
        document.addEventListener('keypress', this.handleKeyPress.bind(this));
    }

    handleKeyDown(e) {
        // Only track input fields
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
            const now = Date.now();
            this.keystrokes.push(now);

            // Keep only recent keystrokes
            if (this.keystrokes.length > 20) {
                this.keystrokes.shift();
            }

            // Clear timer
            if (this.timer) {
                clearTimeout(this.timer);
            }

            // Set timer to clear keystrokes
            this.timer = setTimeout(() => {
                this.keystrokes = [];
            }, this.timeout);
        }
    }

    handleKeyPress(e) {
        // Check for Enter key
        if (e.key === 'Enter' && (e.target.tagName === 'INPUT' ||
                                   e.target.tagName === 'TEXTAREA')) {

            // Check if this was scanner input
            if (this.isScannerInput()) {
                e.preventDefault();
                this.handleScan(e.target);
            }
        }
    }

    isScannerInput() {
        // Need minimum number of keystrokes
        if (this.keystrokes.length < this.minLength) {
            return false;
        }

        // Calculate timing
        const first = this.keystrokes[0];
        const last = this.keystrokes[this.keystrokes.length - 1];
        const duration = last - first;
        const avgTime = duration / this.keystrokes.length;

        // Check if average time is below threshold
        return avgTime < this.threshold;
    }

    handleScan(input) {
        const value = input.value;

        // Clear keystrokes
        this.keystrokes = [];

        // Call scan callback
        if (this.onScan) {
            this.onScan(value, input);
        }

        // Call submit callback or trigger form submit
        if (this.onSubmit) {
            this.onSubmit(value, input);
        } else {
            // Find parent form and submit
            const form = input.closest('form');
            if (form) {
                // Add visual feedback
                input.classList.add('scanner-success');
                setTimeout(() => input.classList.remove('scanner-success'), 500);

                form.submit();
            }
        }
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Initialize scanner detection
    const scanner = new BarcodeScanner({
        threshold: 50,
        minLength: 3,
        onScan: function(value, input) {
            console.log('Barcode scanned:', value);
        }
    });

    // Make available globally for debugging
    window.barcodeScanner = scanner;
});
```

#### 2. Integration with Flask Forms
```javascript
/**
 * Flask-specific barcode scanner integration
 */
document.addEventListener('DOMContentLoaded', function() {
    const scanner = new BarcodeScanner({
        threshold: 50,
        minLength: 3,

        onSubmit: function(value, input) {
            // Determine action based on form ID
            const form = input.closest('form');
            const formId = form.id;

            if (formId === 'transfer-form') {
                // Handle transfer form submission
                handleTransferScan(value, form);
            } else if (formId === 'sales-form') {
                // Handle sales form submission
                handleSalesScan(value, form);
            } else {
                // Default form submission
                form.submit();
            }
        }
    });
});

async function handleTransferScan(serialNumber, form) {
    // Validate serial number via AJAX
    const response = await fetch(`/transfer/api/validate?serial=${serialNumber}`);
    const data = await response.json();

    if (data.valid) {
        // Update form with item details
        document.getElementById('current-location').value = data.location;
        document.getElementById('item-preview').innerHTML = `
            <p><strong>SKU:</strong> ${data.sku}</p>
            <p><strong>Category:</strong> ${data.category}</p>
            <p><strong>Type:</strong> ${data.type}</p>
        `;
    } else {
        // Show error
        alert(data.error || 'Item not found');
        form.reset();
    }
}

async function handleSalesScan(serialNumber, form) {
    // Add item to cart via AJAX
    const response = await fetch('/sales/api/add-item', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ serial_number: serialNumber })
    });

    const data = await response.json();

    if (data.success) {
        // Update cart display
        updateCartDisplay(data.cart);
        form.reset();
    } else {
        // Show error
        alert(data.error || 'Failed to add item');
        form.reset();
    }
}
```

#### 3. CSS for Visual Feedback
```css
/* Scanner visual feedback */
input.scanner-success {
    border-color: #28a745 !important;
    box-shadow: 0 0 0 0.2rem rgba(40, 167, 69, 0.25) !important;
    animation: pulse 0.5s;
}

input.scanner-error {
    border-color: #dc3545 !important;
    box-shadow: 0 0 0 0.2rem rgba(220, 53, 69, 0.25) !important;
    animation: shake 0.5s;
}

@keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.02); }
}

@keyframes shake {
    0%, 100% { transform: translateX(0); }
    25% { transform: translateX(-5px); }
    75% { transform: translateX(5px); }
}

/* Scanner-focused input styling */
input[data-scanner="true"] {
    font-family: 'Courier New', monospace;
    font-size: 1.1em;
    letter-spacing: 1px;
    text-transform: uppercase;
}
```

---

### Additional Resources and References

#### Python CSV Documentation
- [Python csv module documentation](https://docs.python.org/3/library/csv.html)
- [Flask file uploads pattern](https://flask.palletsprojects.com/en/latest/patterns/fileuploads/)

#### Barcode Scanner Libraries
- [keyscannerjs - JavaScript barcode scanner detection](https://github.com/namshi/keyscannerjs)
- [QuaggaJS - Barcode scanner for images (alternative approach)](https://serratus.github.io/quaggaJS/)

#### Flask-SQLAlchemy
- [Flask-SQLAlchemy documentation](https://flask-sqlalchemy.palletsprojects.com/)
- [SQLAlchemy ORM tutorial](https://docs.sqlalchemy.org/en/20/orm/tutorial.html)

#### Security Best Practices
- [Flask security checklist](https://flask.palletsprojects.com/en/latest/security/)
- [OWASP file upload guidelines](https://owasp.org/www-community/vulnerabilities/Unrestricted_File_Upload)
