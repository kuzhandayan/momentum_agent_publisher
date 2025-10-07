// Enhanced Toast Notification System - Common Functions
// This file provides consistent toast notifications across all templates

// Toast container management
function ensureToastContainer() {
    let container = document.getElementById('toastContainer');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        container.id = 'toastContainer';
        document.body.appendChild(container);
    }
    return container;
}

// Main toast function
function showToast(message, type = 'info', title = null, duration = 5000) {
    const container = ensureToastContainer();
    
    // Create toast element
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    // Set toast content
    if (title) {
        toast.innerHTML = `
            <div class="toast-header">
                <div class="toast-title">${title}</div>
                <button class="toast-close" onclick="this.parentElement.parentElement.remove()">&times;</button>
            </div>
            <div class="toast-message">${message}</div>
        `;
    } else {
        toast.innerHTML = `
            <div class="toast-header">
                <div class="toast-title">${getToastTitle(type)}</div>
                <button class="toast-close" onclick="this.parentElement.parentElement.remove()">&times;</button>
            </div>
            <div class="toast-message">${message}</div>
        `;
    }

    // Add to container
    container.appendChild(toast);

    // Auto-remove after duration
    setTimeout(() => {
        if (toast.parentElement) {
            toast.style.animation = 'slideOutRight 0.3s ease';
            setTimeout(() => {
                if (toast.parentElement) {
                    toast.remove();
                }
            }, 300);
        }
    }, duration);

    return toast;
}

// Get default title based on type
function getToastTitle(type) {
    const titles = {
        'success': '✅ Success',
        'error': '❌ Error',
        'warning': '⚠️ Warning',
        'info': 'ℹ️ Info'
    };
    return titles[type] || titles['info'];
}

// Convenience functions for common toast types
function showSuccess(message, title = null, duration = 5000) {
    return showToast(message, 'success', title, duration);
}

function showError(message, title = null, duration = 7000) {
    return showToast(message, 'error', title, duration);
}

function showWarning(message, title = null, duration = 6000) {
    return showToast(message, 'warning', title, duration);
}

function showInfo(message, title = null, duration = 5000) {
    return showToast(message, 'info', title, duration);
}

// Global error handlers
function setupGlobalErrorHandlers() {
    // Handle unhandled errors
    window.addEventListener('error', function(event) {
        console.error('Global error caught:', event.error);
        showError('An unexpected error occurred. Please try again.', 'System Error');
    });

    // Handle unhandled promise rejections
    window.addEventListener('unhandledrejection', function(event) {
        console.error('Unhandled promise rejection:', event.reason);
        showError('A network or system error occurred. Please check your connection and try again.', 'Connection Error');
    });

    // Override console.error to show toast for user-facing errors
    const originalConsoleError = console.error;
    console.error = function(...args) {
        originalConsoleError.apply(console, args);
        
        // Show toast for user-facing errors
        const errorMessage = args.join(' ');
        if (errorMessage.includes('AI generation failed') || 
            errorMessage.includes('Upload error') || 
            errorMessage.includes('Error:') ||
            errorMessage.includes('Failed') ||
            errorMessage.includes('error')) {
            showError('An error occurred. Please try again.', 'Error');
        }
    };
}

// Initialize toast system
function initToastSystem() {
    ensureToastContainer();
    setupGlobalErrorHandlers();
    console.log('🚀 Enhanced toast notification system loaded');
}

// Auto-initialize when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initToastSystem);
} else {
    initToastSystem();
}
