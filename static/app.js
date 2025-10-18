// Live price calculation for sales
document.addEventListener('DOMContentLoaded', function() {
    const productSelect = document.getElementById('product_id');
    const quantityInput = document.getElementById('quantity');
    const subtotalDisplay = document.getElementById('subtotal');
    
    if (productSelect && quantityInput && subtotalDisplay) {
        function calculateSubtotal() {
            const selectedOption = productSelect.options[productSelect.selectedIndex];
            const price = selectedOption.getAttribute('data-price');
            const quantity = quantityInput.value;
            
            if (price && quantity) {
                const subtotal = parseInt(price) * parseInt(quantity);
                subtotalDisplay.textContent = 'KSh ' + subtotal.toLocaleString();
            } else {
                subtotalDisplay.textContent = 'KSh 0';
            }
        }
        
        productSelect.addEventListener('change', calculateSubtotal);
        quantityInput.addEventListener('input', calculateSubtotal);
        
        // Initial calculation
        calculateSubtotal();
    }
    
    // Auto-focus first input in forms
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        const firstInput = form.querySelector('input, select, textarea');
        if (firstInput) {
            firstInput.focus();
        }
    });
    
    // Flash message auto-hide
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 300);
        }, 5000);
    });
});

// Print receipt functionality
function printReceipt() {
    window.print();
}

// Format currency display
function formatCurrency(amount) {
    return 'KSh ' + parseInt(amount).toLocaleString();
}