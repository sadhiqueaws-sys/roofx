/**
 * RoofX Construction - Main JavaScript Module
 * Modern ES6+ implementation with modular architecture
 * Optimized for heavy industrial construction materials website
 */

// Application configuration
const CONFIG = {
    API_BASE_URL: 'http://localhost:5000/api',
    DEBOUNCE_DELAY: 300,
    ANIMATION_DURATION: 600,
    LAZY_LOAD_THRESHOLD: 100,
    SCROLL_THRESHOLD: 50
};

// Application state management
class AppState {
    constructor() {
        this.isNavbarScrolled = false;
        this.currentGalleryFilter = 'all';
        this.isLoading = false;
        this.contacts = [];
        this.pagination = {
            page: 1,
            perPage: 50,
            total: 0,
            pages: 0
        };
    }
}

// Global state instance
const appState = new AppState();

// Utility functions
class Utils {
    static debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    static validateEmail(email) {
        const pattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
        return pattern.test(email);
    }

    static validatePhone(phone) {
        const digitsOnly = phone.replace(/\D/g, '');
        return digitsOnly.length >= 10 && digitsOnly.length <= 15;
    }

    static formatPhoneNumber(phone) {
        const cleaned = phone.replace(/\D/g, '');
        if (cleaned.length === 10) {
            return `(${cleaned.slice(0, 3)}) ${cleaned.slice(3, 6)}-${cleaned.slice(6)}`;
        }
        return phone;
    }

    static showError(message, duration = 5000) {
        this.showMessage(message, 'error', duration);
    }

    static showSuccess(message, duration = 5000) {
        this.showMessage(message, 'success', duration);
    }

    static showMessage(message, type, duration) {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type === 'error' ? 'danger' : 'success'} alert-dismissible fade show position-fixed`;
        alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        document.body.appendChild(alertDiv);

        if (duration > 0) {
            setTimeout(() => {
                if (alertDiv.parentNode) {
                    alertDiv.parentNode.removeChild(alertDiv);
                }
            }, duration);
        }
    }

    static async fetchWithRetry(url, options = {}, retries = 3) {
        for (let i = 0; i < retries; i++) {
            try {
                const response = await fetch(url, options);
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return await response.json();
            } catch (error) {
                if (i === retries - 1) throw error;
                await new Promise(resolve => setTimeout(resolve, 1000 * (i + 1)));
            }
        }
    }
}

// DOM manipulation utilities
class DOMHelper {
    static $(selector) {
        return document.querySelector(selector);
    }

    static $$(selector) {
        return document.querySelectorAll(selector);
    }

    static createElement(tag, attributes = {}, content = '') {
        const element = document.createElement(tag);
        Object.entries(attributes).forEach(([key, value]) => {
            if (key === 'className') {
                element.className = value;
            } else if (key === 'innerHTML') {
                element.innerHTML = value;
            } else {
                element.setAttribute(key, value);
            }
        });
        if (content) {
            element.textContent = content;
        }
        return element;
    }

    static addEventListeners(element, events) {
        Object.entries(events).forEach(([event, handler]) => {
            element.addEventListener(event, handler);
        });
    }
}

// API service layer
class ApiService {
    static async submitContact(formData) {
        return Utils.fetchWithRetry(`${CONFIG.API_BASE_URL}/contact`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
    }

    static async getContacts(page = 1, perPage = 50, status = '') {
        const params = new URLSearchParams({
            page: page.toString(),
            per_page: perPage.toString()
        });
        if (status) params.append('status', status);
        
        return Utils.fetchWithRetry(`${CONFIG.API_BASE_URL}/contacts?${params}`);
    }

    static async updateContactStatus(contactId, status) {
        return Utils.fetchWithRetry(`${CONFIG.API_BASE_URL}/contacts/${contactId}/status`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ status })
        });
    }

    static async healthCheck() {
        return Utils.fetchWithRetry(`${CONFIG.API_BASE_URL}/health`);
    }
}

// Animation Module
class AnimationModule {
    static init() {
        return new Promise((resolve) => {
            this.setupErrorHandling();
            this.setupPerformanceMonitoring();
            resolve();
        });
    }

    static setupErrorHandling() {
        // Image error handling with fallback
        document.addEventListener('error', (e) => {
            if (e.target.tagName === 'IMG') {
                e.target.src = this.getFallbackImage();
                e.target.alt = 'Image not available';
            }
        }, true);
    }

    static getFallbackImage() {
        return 'data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMzAwIiBoZWlnaHQ9IjIwMCIgdmlld0JveD0iMCAwIDMwMCAyMDAiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIzMDAiIGhlaWdodD0iMjAwIiBmaWxsPSIjRjNGNEY2Ii8+CjxwYXRoIGQ9Ik0xMjUgNzVIMTc1VjEyNUgxMjVWNzVaIiBmaWxsPSIjOUNBM0FGIi8+CjxwYXRoIGQ9Ik0xMzcuNSA5My43NUwxNjIuNSAxMTIuNUwxMzcuNSAxMzEuMjVWMjAwSDE2Mi41VjEzMS4yNUwxODcuNSAxMTIuNUwxNjIuNSA5My43NVYyNUgxMzcuNVY5My43NVoiIGZpbGw9IiM5Q0EzQUYiLz4KPHN2ZyB3aWR0aD0iNjAiIGhlaWdodD0iNjAiIHZpZXdCb3g9IjAgMCA2MCA2MCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIiB4PSIxMjAiIHk9IjcwIj4KPGNpcmNsZSBjeD0iMzAiIGN5PSIzMCIgcj0iMjgiIHN0cm9rZT0iIzlDQTNBRiIgc3Ryb2tlLXdpZHRoPSI0Ii8+CjxwYXRoIGQ9Ik0yMCAzMEg0ME0zMCAyMFY0ME0yMy4zIDIzLjNMMzYuNyAzNi43TTM2LjcgMjMuM0wyMy4zIDM2LjciIHN0cm9rZT0iIzlDQTNBRiIgc3Ryb2tlLXdpZHRoPSI0IiBzdHJva2UtbGluZWNhcD0icm91bmQiLz4KPC9zdmc+Cjwvc3ZnPgo=';
    }

    static setupPerformanceMonitoring() {
        // Monitor page load performance
        window.addEventListener('load', () => {
            const loadTime = performance.now();
            console.log(`%c🚀 Page loaded in ${loadTime.toFixed(2)}ms`, 'color: #10b981; font-size: 12px;');
        });

        // Monitor API response times
        const originalFetch = window.fetch;
        window.fetch = async (...args) => {
            const start = performance.now();
            try {
                const response = await originalFetch(...args);
                const end = performance.now();
                console.log(`%c🌐 API call to ${args[0]} took ${(end - start).toFixed(2)}ms`, 'color: #3b82f6; font-size: 10px;');
                return response;
            } catch (error) {
                const end = performance.now();
                console.error(`%c❌ API call to ${args[0]} failed after ${(end - start).toFixed(2)}ms`, 'color: #ef4444; font-size: 10px;');
                throw error;
            }
        };
    }
}

// Performance Module
class PerformanceModule {
    static init() {
        return new Promise((resolve) => {
            this.optimizeImages();
            this.setupResourceHints();
            this.monitorWebVitals();
            resolve();
        });
    }

    static optimizeImages() {
        // Add loading="lazy" to all images that don't have it
        const images = DOMHelper.$$('img:not([loading])');
        images.forEach(img => {
            if (!img.hasAttribute('loading')) {
                img.setAttribute('loading', 'lazy');
            }
        });
    }

    static setupResourceHints() {
        // Preload critical resources
        const criticalResources = [
            { href: 'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css', as: 'style' },
            { href: 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css', as: 'style' }
        ];

        criticalResources.forEach(resource => {
            if (!DOMHelper.$(`link[href="${resource.href}"]`)) {
                const link = DOMHelper.createElement('link', {
                    rel: 'preload',
                    href: resource.href,
                    as: resource.as
                });
                document.head.appendChild(link);
            }
        });
    }

    static monitorWebVitals() {
        // Monitor Core Web Vitals if available
        if ('PerformanceObserver' in window) {
            try {
                // Monitor Largest Contentful Paint
                const lcpObserver = new PerformanceObserver((list) => {
                    const entries = list.getEntries();
                    const lastEntry = entries[entries.length - 1];
                    console.log(`%c📊 LCP: ${lastEntry.startTime.toFixed(2)}ms`, 'color: #8b5cf6; font-size: 10px;');
                });
                lcpObserver.observe({ entryTypes: ['largest-contentful-paint'] });

                // Monitor First Input Delay
                const fidObserver = new PerformanceObserver((list) => {
                    const entries = list.getEntries();
                    entries.forEach(entry => {
                        console.log(`%c⚡ FID: ${entry.processingStart - entry.startTime.toFixed(2)}ms`, 'color: #f59e0b; font-size: 10px;');
                    });
                });
                fidObserver.observe({ entryTypes: ['first-input'] });

                // Monitor Cumulative Layout Shift
                let clsScore = 0;
                const clsObserver = new PerformanceObserver((list) => {
                    for (const entry of list.getEntries()) {
                        if (!entry.hadRecentInput) {
                            clsScore += entry.value;
                        }
                    }
                    console.log(`%c📈 CLS: ${clsScore.toFixed(4)}`, 'color: #ef4444; font-size: 10px;');
                });
                clsObserver.observe({ entryTypes: ['layout-shift'] });
            } catch (error) {
                console.warn('Web Vitals monitoring not fully supported:', error);
            }
        }
    }
}

// Industrial Materials Catalog Module (New)
class MaterialsCatalogModule {
    static init() {
        return new Promise((resolve) => {
            this.setupMaterialFilters();
            this.setupMaterialSearch();
            this.setupMaterialComparison();
            resolve();
        });
    }

    static setupMaterialFilters() {
        const filterButtons = DOMHelper.$$('.material-filter .btn');
        const materialCards = DOMHelper.$$('.material-card');
        
        if (filterButtons.length === 0 || materialCards.length === 0) return;

        filterButtons.forEach(button => {
            button.addEventListener('click', () => {
                filterButtons.forEach(btn => btn.classList.remove('active'));
                button.classList.add('active');
                
                const materialType = button.getAttribute('data-material');
                this.filterMaterials(materialType, materialCards);
            });
        });
    }

    static filterMaterials(materialType, cards) {
        cards.forEach(card => {
            const materials = card.getAttribute('data-materials').split(' ');
            const shouldShow = materialType === 'all' || materials.includes(materialType);
            
            card.style.display = shouldShow ? 'block' : 'none';
            if (shouldShow) {
                setTimeout(() => card.classList.add('fade-in'), 50);
            } else {
                card.classList.remove('fade-in');
            }
        });
    }

    static setupMaterialSearch() {
        const searchInput = DOMHelper.$('#materialSearch');
        if (!searchInput) return;

        const handleSearch = Utils.debounce(() => {
            const query = searchInput.value.toLowerCase().trim();
            const materialCards = DOMHelper.$$('.material-card');
            
            materialCards.forEach(card => {
                const title = card.querySelector('.material-title')?.textContent.toLowerCase() || '';
                const description = card.querySelector('.material-description')?.textContent.toLowerCase() || '';
                
                const matches = title.includes(query) || description.includes(query);
                card.style.display = matches ? 'block' : 'none';
            });
        }, CONFIG.DEBOUNCE_DELAY);

        searchInput.addEventListener('input', handleSearch);
    }

    static setupMaterialComparison() {
        const compareButtons = DOMHelper.$$('.compare-material');
        const comparisonPanel = DOMHelper.$('#comparisonPanel');
        
        if (compareButtons.length === 0 || !comparisonPanel) return;

        const selectedMaterials = new Set();

        compareButtons.forEach(button => {
            button.addEventListener('click', () => {
                const materialId = button.getAttribute('data-material-id');
                
                if (selectedMaterials.has(materialId)) {
                    selectedMaterials.delete(materialId);
                    button.classList.remove('active');
                } else if (selectedMaterials.size < 3) {
                    selectedMaterials.add(materialId);
                    button.classList.add('active');
                } else {
                    Utils.showError('You can compare up to 3 materials at a time');
                    return;
                }
                
                this.updateComparisonPanel(selectedMaterials, comparisonPanel);
            });
        });
    }

    static updateComparisonPanel(selectedMaterials, panel) {
        if (selectedMaterials.size === 0) {
            panel.style.display = 'none';
            return;
        }

        panel.style.display = 'block';
        // Implementation for comparison panel update would go here
        console.log('Selected materials for comparison:', Array.from(selectedMaterials));
    }
}

// Add MaterialsCatalogModule to initialization
// Update the main initialization to include this new module
document.addEventListener('DOMContentLoaded', function() {
    console.log('%c🏗️ RoofX Construction - Industrial Materials Platform', 'color: #1e3a8a; font-size: 20px; font-weight: bold;');
    console.log('%cBuilt with modern ES6+ architecture', 'color: #3b82f6; font-size: 14px;');
    
    // Initialize all modules including the new materials catalog
    Promise.all([
        NavigationModule.init(),
        GalleryModule.init(),
        ContactModule.init(),
        ScrollEffectsModule.init(),
        AnimationModule.init(),
        PerformanceModule.init(),
        MaterialsCatalogModule.init()
    ]).then(() => {
        console.log('✅ All modules initialized successfully');
        
        // Health check for backend
        ApiService.healthCheck().then(result => {
            if (result.success) {
                console.log('%c🔗 Backend connected successfully', 'color: #10b981; font-size: 12px;');
            } else {
                console.warn('%c⚠️ Backend connection failed', 'color: #f59e0b; font-size: 12px;');
            }
        }).catch(() => {
            console.warn('%c❌ Backend not available', 'color: #ef4444; font-size: 12px;');
        });
    }).catch(error => {
        console.error('❌ Module initialization failed:', error);
    });
});

// Navigation Module
class NavigationModule {
    static init() {
        return new Promise((resolve) => {
            this.setupNavbarScroll();
            this.setupMobileMenu();
            this.setupSmoothScrolling();
            resolve();
        });
    }

    static setupNavbarScroll() {
        const navbar = DOMHelper.$('.navbar');
        if (!navbar) return;

        const handleScroll = Utils.debounce(() => {
            const scrolled = window.scrollY > CONFIG.SCROLL_THRESHOLD;
            
            if (scrolled !== appState.isNavbarScrolled) {
                appState.isNavbarScrolled = scrolled;
                
                if (scrolled) {
                    navbar.style.background = 'rgba(31, 41, 55, 0.98)';
                    navbar.style.boxShadow = '0 4px 20px rgba(0, 0, 0, 0.15)';
                } else {
                    navbar.style.background = 'rgba(31, 41, 55, 0.95)';
                    navbar.style.boxShadow = '0 2px 10px rgba(0, 0, 0, 0.1)';
                }
            }
        }, CONFIG.DEBOUNCE_DELAY);

        window.addEventListener('scroll', handleScroll, { passive: true });
    }

    static setupMobileMenu() {
        const navbarToggler = DOMHelper.$('.navbar-toggler');
        const navbarCollapse = DOMHelper.$('.navbar-collapse');
        
        if (!navbarToggler || !navbarCollapse) return;

        // Close mobile menu when clicking outside
        document.addEventListener('click', (e) => {
            const isClickInside = navbarCollapse.contains(e.target) || navbarToggler.contains(e.target);
            
            if (!isClickInside && navbarCollapse.classList.contains('show')) {
                bootstrap.Collapse.getInstance(navbarCollapse).hide();
            }
        });

        // Close mobile menu when clicking on nav links
        const navLinks = navbarCollapse.querySelectorAll('.nav-link');
        navLinks.forEach(link => {
            link.addEventListener('click', () => {
                if (navbarCollapse.classList.contains('show')) {
                    bootstrap.Collapse.getInstance(navbarCollapse).hide();
                }
            });
        });
    }

    static setupSmoothScrolling() {
        const anchorLinks = DOMHelper.$$('a[href^="#"]');
        
        anchorLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                
                const targetId = link.getAttribute('href').substring(1);
                const targetElement = DOMHelper.$(`#${targetId}`);
                
                if (targetElement) {
                    const navbarHeight = DOMHelper.$('.navbar').offsetHeight;
                    const targetPosition = targetElement.offsetTop - navbarHeight - 20;
                    
                    window.scrollTo({
                        top: targetPosition,
                        behavior: 'smooth'
                    });
                }
            });
        });
    }
}

// Gallery Module
class GalleryModule {
    static init() {
        return new Promise((resolve) => {
            this.setupGalleryFilter();
            this.setupLightbox();
            this.setupLazyLoading();
            resolve();
        });
    }

    static setupGalleryFilter() {
        const filterButtons = DOMHelper.$$('.gallery-filter .btn');
        const galleryItems = DOMHelper.$$('.gallery-item');
        
        if (filterButtons.length === 0 || galleryItems.length === 0) return;

        filterButtons.forEach(button => {
            button.addEventListener('click', () => {
                // Update active state
                filterButtons.forEach(btn => btn.classList.remove('active'));
                button.classList.add('active');
                
                const filter = button.getAttribute('data-filter');
                appState.currentGalleryFilter = filter;
                
                this.filterGalleryItems(filter, galleryItems);
            });
        });

        // Initialize gallery items
        setTimeout(() => {
            galleryItems.forEach(item => item.classList.add('show'));
        }, 100);
    }

    static filterGalleryItems(filter, items) {
        items.forEach(item => {
            const categories = item.getAttribute('data-category').split(' ');
            const shouldShow = filter === 'all' || categories.includes(filter);
            
            if (shouldShow) {
                item.classList.remove('hide');
                setTimeout(() => item.classList.add('show'), 100);
            } else {
                item.classList.remove('show');
                setTimeout(() => item.classList.add('hide'), 100);
            }
        });
    }

    static setupLightbox() {
        const viewButtons = DOMHelper.$$('.view-image');
        const modal = DOMHelper.$('#imageModal');
        const modalImage = DOMHelper.$('#modalImage');
        
        if (viewButtons.length === 0 || !modal || !modalImage) return;

        viewButtons.forEach(button => {
            button.addEventListener('click', () => {
                const imageUrl = button.getAttribute('data-image');
                modalImage.src = imageUrl;
                
                const modalInstance = new bootstrap.Modal(modal);
                modalInstance.show();
            });
        });
    }

    static setupLazyLoading() {
        if (!('IntersectionObserver' in window)) return;

        const images = DOMHelper.$$('img[data-src]');
        
        const imageObserver = new IntersectionObserver((entries, observer) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const img = entry.target;
                    img.src = img.dataset.src;
                    img.classList.remove('lazy');
                    observer.unobserve(img);
                }
            });
        });

        images.forEach(img => imageObserver.observe(img));
    }
}

// Contact Module
class ContactModule {
    static init() {
        return new Promise((resolve) => {
            this.setupContactForm();
            this.setupRealTimeValidation();
            resolve();
        });
    }

    static setupContactForm() {
        const contactForm = DOMHelper.$('#contactForm');
        if (!contactForm) return;

        contactForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            if (appState.isLoading) return;
            
            const formData = new FormData(contactForm);
            const data = {
                name: formData.get('name')?.trim(),
                email: formData.get('email')?.trim().toLowerCase(),
                phone: formData.get('phone')?.trim(),
                service: formData.get('service')?.trim() || null,
                subject: formData.get('subject')?.trim() || null,
                message: formData.get('message')?.trim()
            };

            // Client-side validation
            if (!this.validateFormData(data)) {
                return;
            }

            this.setLoadingState(true);

            try {
                const result = await ApiService.submitContact(data);
                
                if (result.success) {
                    Utils.showSuccess('Thank you for your message! We will get back to you within 24 hours.');
                    contactForm.reset();
                    this.clearValidationStates();
                    
                    // Scroll to top of form
                    contactForm.scrollIntoView({ behavior: 'smooth', block: 'start' });
                } else {
                    Utils.showError(result.message || 'Failed to submit form. Please try again.');
                }
            } catch (error) {
                console.error('Contact submission error:', error);
                Utils.showError('Network error. Please check your connection and try again.');
            } finally {
                this.setLoadingState(false);
            }
        });
    }

    static validateFormData(data) {
        const errors = [];

        // Required fields
        if (!data.name || data.name.length < 2) {
            errors.push('Name must be at least 2 characters long');
        }
        if (!data.email || !Utils.validateEmail(data.email)) {
            errors.push('Valid email address is required');
        }
        if (!data.phone || !Utils.validatePhone(data.phone)) {
            errors.push('Valid phone number is required');
        }
        if (!data.message || data.message.length < 10) {
            errors.push('Message must be at least 10 characters long');
        }

        if (errors.length > 0) {
            Utils.showError(errors.join('. '));
            return false;
        }

        return true;
    }

    static setLoadingState(isLoading) {
        appState.isLoading = isLoading;
        
        const submitButton = DOMHelper.$('#contactForm button[type="submit"]');
        const btnText = submitButton?.querySelector('.btn-text');
        const btnLoading = submitButton?.querySelector('.btn-loading');
        
        if (submitButton) {
            submitButton.disabled = isLoading;
            if (btnText) btnText.style.display = isLoading ? 'none' : 'inline-block';
            if (btnLoading) btnLoading.style.display = isLoading ? 'inline-block' : 'none';
        }
    }

    static clearValidationStates() {
        const inputs = DOMHelper.$$('#contactForm .form-control, #contactForm .form-select');
        inputs.forEach(input => input.classList.remove('is-invalid'));
    }

    static setupRealTimeValidation() {
        const inputs = DOMHelper.$$('#contactForm .form-control, #contactForm .form-select');
        
        inputs.forEach(input => {
            // Blur validation
            input.addEventListener('blur', () => {
                if (input.hasAttribute('required') && !input.value.trim()) {
                    input.classList.add('is-invalid');
                } else if (input.type === 'email' && input.value && !Utils.validateEmail(input.value)) {
                    input.classList.add('is-invalid');
                } else if (input.type === 'tel' && input.value && !Utils.validatePhone(input.value)) {
                    input.classList.add('is-invalid');
                } else {
                    input.classList.remove('is-invalid');
                }
            });

            // Input validation clear
            input.addEventListener('input', () => {
                input.classList.remove('is-invalid');
            });
        });
    }
}

// Scroll Effects Module
class ScrollEffectsModule {
    static init() {
        return new Promise((resolve) => {
            this.setupScrollToTop();
            this.setupScrollAnimations();
            resolve();
        });
    }

    static setupScrollToTop() {
        const scrollToTopBtn = DOMHelper.createElement('button', {
            className: 'scroll-to-top',
            innerHTML: '<i class="fas fa-arrow-up"></i>',
            style: `
                position: fixed;
                bottom: 30px;
                right: 30px;
                width: 50px;
                height: 50px;
                background: linear-gradient(135deg, var(--primary-color), var(--secondary-color));
                color: white;
                border: none;
                border-radius: 50%;
                cursor: pointer;
                z-index: 1000;
                display: none;
                align-items: center;
                justify-content: center;
                font-size: 1.2rem;
                box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
                transition: all 0.3s ease;
            `
        });

        // Hover effects
        scrollToTopBtn.addEventListener('mouseenter', () => {
            scrollToTopBtn.style.transform = 'scale(1.1)';
            scrollToTopBtn.style.boxShadow = '0 8px 25px rgba(0, 0, 0, 0.3)';
        });

        scrollToTopBtn.addEventListener('mouseleave', () => {
            scrollToTopBtn.style.transform = 'scale(1)';
            scrollToTopBtn.style.boxShadow = '0 5px 15px rgba(0, 0, 0, 0.2)';
        });

        // Click handler
        scrollToTopBtn.addEventListener('click', () => {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });

        // Scroll visibility
        window.addEventListener('scroll', Utils.debounce(() => {
            scrollToTopBtn.style.display = window.scrollY > 300 ? 'flex' : 'none';
        }, CONFIG.DEBOUNCE_DELAY), { passive: true });

        document.body.appendChild(scrollToTopBtn);
    }

    static setupScrollAnimations() {
        if (!('IntersectionObserver' in window)) return;

        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';

                    // Staggered animation for multiple elements
                    if (entry.target.classList.matches('service-card, .feature-box, .value-card, .team-card')) {
                        const parent = entry.target.parentElement;
                        const siblings = parent.querySelectorAll(entry.target.tagName);
                        const index = Array.from(siblings).indexOf(entry.target);
                        entry.target.style.transitionDelay = `${index * 0.1}s`;
                    }
                }
            });
        }, observerOptions);

        // Observe elements for animation
        const animatedElements = DOMHelper.$$('.service-card, .feature-box, .value-card, .team-card, .process-card, .product-card, .mission-vision-card');
        
        animatedElements.forEach(element => {
            element.style.opacity = '0';
            element.style.transform = 'translateY(30px)';
            element.style.transition = `opacity ${CONFIG.ANIMATION_DURATION}ms ease, transform ${CONFIG.ANIMATION_DURATION}ms ease`;
            observer.observe(element);
        });
    }
}
