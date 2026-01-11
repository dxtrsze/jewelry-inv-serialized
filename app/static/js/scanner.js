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
