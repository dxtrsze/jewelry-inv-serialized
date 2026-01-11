/**
 * Main JavaScript utilities for the jewelry inventory application.
 * Enhanced with warm light yellow design theme interactions.
 */

// =====================================================
// TOAST NOTIFICATIONS
// =====================================================
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} alert-dismissible fade show`;
    toast.style.cssText = 'position: fixed; top: 100px; right: 30px; z-index: 9999; min-width: 320px; box-shadow: 0 12px 40px rgba(0,0,0,0.15); animation: slideInRight 0.4s ease forwards;';
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(toast);

    // Auto-remove after 4 seconds
    setTimeout(() => {
        toast.style.animation = 'slideOutRight 0.4s ease forwards';
        setTimeout(() => {
            toast.remove();
        }, 400);
    }, 4000);
}

// Add slide animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(100px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    @keyframes slideOutRight {
        from {
            opacity: 1;
            transform: translateX(0);
        }
        to {
            opacity: 0;
            transform: translateX(100px);
        }
    }
`;
document.head.appendChild(style);

// Format currency helper
function formatCurrency(amount) {
    if (amount === null || amount === undefined) {
        return 'Php 0.00';
    }
    return 'Php ' + parseFloat(amount).toFixed(2).replace(/\d(?=(\d{3})+\.)/g, '$&,');
}

// Format date helper
function formatDate(date) {
    if (!date) return '';
    const d = new Date(date);
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

// Confirm action helper
function confirmAction(message) {
    return confirm(message);
}

// AJAX helper
async function fetchJSON(url, options = {}) {
    try {
        const response = await fetch(url, {
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            },
            ...options
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('Fetch error:', error);
        throw error;
    }
}

// Auto-focus helper for scanner inputs
function autoFocusScannerInput() {
    const scannerInput = document.querySelector('input[data-scanner="true"]');
    if (scannerInput) {
        scannerInput.focus();
    }
}

// =====================================================
// SCROLL TO TOP BUTTON
// =====================================================
function initScrollToTop() {
    const scrollButton = document.createElement('button');
    scrollButton.className = 'scroll-top';
    scrollButton.innerHTML = '<i class="bi bi-arrow-up"></i>';
    scrollButton.setAttribute('aria-label', 'Scroll to top');
    document.body.appendChild(scrollButton);

    // Show/hide button based on scroll position
    window.addEventListener('scroll', () => {
        if (window.pageYOffset > 300) {
            scrollButton.classList.add('visible');
        } else {
            scrollButton.classList.remove('visible');
        }
    });

    // Scroll to top on click
    scrollButton.addEventListener('click', () => {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

// =====================================================
// ENHANCED TABLE INTERACTIONS
// =====================================================
function initTableInteractions() {
    const tables = document.querySelectorAll('.table');

    tables.forEach(table => {
        const rows = table.querySelectorAll('tbody tr');

        rows.forEach(row => {
            // Add hover effect
            row.addEventListener('mouseenter', function() {
                this.style.transform = 'scale(1.01)';
                this.style.transition = 'all 0.2s ease';
            });

            row.addEventListener('mouseleave', function() {
                this.style.transform = 'scale(1)';
            });
        });
    });
}

// =====================================================
// CARD ANIMATIONS ON SCROLL
// =====================================================
function initCardAnimations() {
    const cards = document.querySelectorAll('.card, .stat-card');

    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        card.style.transition = `all 0.6s ease ${index * 0.1}s`;
        observer.observe(card);
    });
}

// =====================================================
// SEARCH BOX ENHANCEMENTS
// =====================================================
function initSearchBox() {
    const searchInputs = document.querySelectorAll('.search-box input');

    searchInputs.forEach(input => {
        // Add loading state
        let searchTimeout;

        input.addEventListener('input', function() {
            clearTimeout(searchTimeout);

            this.parentElement.classList.add('searching');

            searchTimeout = setTimeout(() => {
                this.parentElement.classList.remove('searching');
            }, 500);
        });
    });
}

// =====================================================
// FORM VALIDATION ENHANCEMENTS
// =====================================================
function initFormValidation() {
    const forms = document.querySelectorAll('form');

    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, select, textarea');

        inputs.forEach(input => {
            // Real-time validation feedback
            input.addEventListener('blur', function() {
                if (this.hasAttribute('required') && !this.value) {
                    this.style.borderColor = '#F44336';
                } else if (this.value) {
                    this.style.borderColor = '#4CAF50';
                }
            });

            input.addEventListener('focus', function() {
                this.style.borderColor = '';
            });
        });
    });
}

// =====================================================
// MODAL ENHANCEMENTS
// =====================================================
function initModalEnhancements() {
    const modals = document.querySelectorAll('.modal');

    modals.forEach(modal => {
        modal.addEventListener('show.bs.modal', function() {
            // Add backdrop blur effect
            const backdrop = document.querySelector('.modal-backdrop');
            if (backdrop) {
                backdrop.style.backdropFilter = 'blur(4px)';
            }
        });
    });
}

// =====================================================
// CONFIRM DIALOG ENHANCEMENT
// =====================================================
function confirmAction(message) {
    // Return a promise for better async handling
    return new Promise((resolve) => {
        const confirmed = window.confirm(message);
        resolve(confirmed);
    });
}

// =====================================================
// QUICK ACTIONS ANIMATION
// =====================================================
function initQuickActions() {
    const quickActions = document.querySelectorAll('.quick-action-item');

    quickActions.forEach((action, index) => {
        action.style.animationDelay = `${index * 0.1}s`;
        action.classList.add('animate-in');
    });
}

// =====================================================
// LOADING SPINNER
// =====================================================
function showLoading(container) {
    const spinner = document.createElement('div');
    spinner.className = 'spinner-container';
    spinner.innerHTML = '<div class="spinner-custom"></div>';
    container.appendChild(spinner);
    return spinner;
}

function hideLoading(spinner) {
    if (spinner) {
        spinner.remove();
    }
}

// =====================================================
// INITIALIZE ALL ENHANCEMENTS
// =====================================================
document.addEventListener('DOMContentLoaded', function() {
    autoFocusScannerInput();
    initScrollToTop();
    initTableInteractions();
    initCardAnimations();
    initSearchBox();
    initFormValidation();
    initModalEnhancements();
    initQuickActions();

    // Add fade-in animation to main content
    const mainContent = document.querySelector('.main-content');
    if (mainContent) {
        mainContent.style.opacity = '0';
        setTimeout(() => {
            mainContent.style.transition = 'opacity 0.6s ease';
            mainContent.style.opacity = '1';
        }, 100);
    }
});

// =====================================================
// EXPORT HELPERS
// =====================================================
window.JewelryApp = {
    showToast,
    formatCurrency,
    formatDate,
    confirmAction,
    showLoading,
    hideLoading,
    fetchJSON
};
