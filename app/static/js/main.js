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

    setTimeout(() => {
        toast.style.animation = 'slideOutRight 0.4s ease forwards';
        setTimeout(() => toast.remove(), 400);
    }, 4000);
}

// Add slide animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from { opacity: 0; transform: translateX(100px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes slideOutRight {
        from { opacity: 1; transform: translateX(0); }
        to { opacity: 0; transform: translateX(100px); }
    }
`;
document.head.appendChild(style);

// =====================================================
// UTILITY FUNCTIONS
// =====================================================
function formatCurrency(amount) {
    if (amount == null) return 'Php 0.00';
    return 'Php ' + parseFloat(amount).toFixed(2).replace(/\d(?=(\d{3})+\.)/g, '$&,');
}

function formatDate(date) {
    if (!date) return '';
    const d = new Date(date);
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

function confirmAction(message) {
    return window.confirm(message);
}

async function fetchJSON(url, options = {}) {
    const response = await fetch(url, {
        headers: { 'Content-Type': 'application/json', ...options.headers },
        ...options
    });
    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
    return await response.json();
}

function autoFocusScannerInput() {
    const scannerInput = document.querySelector('input[data-scanner="true"]');
    if (scannerInput) scannerInput.focus();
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

    window.addEventListener('scroll', () => {
        scrollButton.classList.toggle('visible', window.pageYOffset > 300);
    });

    scrollButton.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}

// =====================================================
// NAVBAR SCROLL BEHAVIOR
// =====================================================
function initNavbarScroll() {
    const navbar = document.querySelector('.navbar');
    if (!navbar) return;

    let lastScrollTop = 0;
    const scrollThreshold = 50;
    let isNavbarHidden = false;

    window.addEventListener('scroll', () => {
        const currentScrollTop = window.pageYOffset || document.documentElement.scrollTop;

        // Always show navbar when at the top
        if (currentScrollTop <= 0) {
            navbar.classList.remove('navbar-hidden');
            isNavbarHidden = false;
            return;
        }

        // Calculate scroll direction
        const scrollDirection = currentScrollTop > lastScrollTop ? 'down' : 'up';
        const scrollDistance = Math.abs(currentScrollTop - lastScrollTop);

        // Only react if significant scroll movement
        if (scrollDistance < 5) {
            lastScrollTop = currentScrollTop;
            return;
        }

        // Hide navbar when scrolling down past threshold
        if (scrollDirection === 'down' && currentScrollTop > scrollThreshold && !isNavbarHidden) {
            navbar.classList.add('navbar-hidden');
            isNavbarHidden = true;
        }
        // Show navbar when scrolling up
        else if (scrollDirection === 'up' && isNavbarHidden) {
            navbar.classList.remove('navbar-hidden');
            isNavbarHidden = false;
        }

        lastScrollTop = currentScrollTop;
    }, { passive: true });
}

// =====================================================
// ENHANCED TABLE INTERACTIONS
// =====================================================
function initTableInteractions() {
    document.querySelectorAll('.table tbody tr').forEach(row => {
        row.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.01)';
        });
        row.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });
}

// =====================================================
// CARD ANIMATIONS ON SCROLL
// =====================================================
function initCardAnimations() {
    const cards = document.querySelectorAll('.card, .stat-card');
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });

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
    document.querySelectorAll('.search-box input').forEach(input => {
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
    document.querySelectorAll('form input, form select, form textarea').forEach(input => {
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
}

// =====================================================
// MODAL ENHANCEMENTS
// =====================================================
function initModalEnhancements() {
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('show.bs.modal', function() {
            const backdrop = document.querySelector('.modal-backdrop');
            if (backdrop) backdrop.style.backdropFilter = 'blur(4px)';
        });
    });
}

// =====================================================
// QUICK ACTIONS ANIMATION
// =====================================================
function initQuickActions() {
    document.querySelectorAll('.quick-action-item').forEach((action, index) => {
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
    if (spinner) spinner.remove();
}

// =====================================================
// MAIN CONTENT FADE-IN
// =====================================================
function initMainContentFade() {
    const mainContent = document.querySelector('.main-content');
    if (mainContent) {
        mainContent.style.opacity = '0';
        setTimeout(() => {
            mainContent.style.transition = 'opacity 0.6s ease';
            mainContent.style.opacity = '1';
        }, 100);
    }
}

// =====================================================
// INITIALIZATION
// =====================================================
document.addEventListener('DOMContentLoaded', function() {
    autoFocusScannerInput();
    initScrollToTop();
    initNavbarScroll();
    initTableInteractions();
    initCardAnimations();
    initSearchBox();
    initFormValidation();
    initModalEnhancements();
    initQuickActions();
    initMainContentFade();
});

// =====================================================
// PUBLIC API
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
