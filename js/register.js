// js/register.js
// Flask Backend Configuration
const API_BASE_URL = 'http://localhost:5000'; // Change to your Flask server address

// Check if app has launched before showing registration
async function checkLaunchStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/api/admin/launch-settings`);
        const settings = await response.json();
        
        // If not launched and not allowed to register, redirect to waitlist
        if (!settings.allow_registration) {
            document.getElementById('register-form')?.style.display = 'none';
            const alertDiv = document.createElement('div');
            alertDiv.className = 'alert alert-warning';
            alertDiv.innerHTML = `
                <h3>📋 Registration Coming Soon!</h3>
                <p>We're preparing our platform for launch. Join our <strong>waitlist</strong> to get early access and be notified when registration opens.</p>
                <a href="waitlist.html" class="btn btn-primary">Join Waitlist</a>
            `;
            const formContainer = document.querySelector('.register-container') || document.body;
            formContainer.insertBefore(alertDiv, formContainer.firstChild);
            return false;
        }
        return true;
    } catch (error) {
        console.warn('Could not check launch status:', error);
        return true; // Allow by default if can't check
    }
}

document.addEventListener('DOMContentLoaded', async function() {
    // Check launch status first
    const canRegister = await checkLaunchStatus();
    if (!canRegister) return;
    // User type selection
    const typeOptions = document.querySelectorAll('.type-option');
    const userTypeInput = document.getElementById('user-type');
    
    typeOptions.forEach(option => {
        option.addEventListener('click', function() {
            // Remove active class from all options
            typeOptions.forEach(opt => opt.classList.remove('active'));
            
            // Add active class to clicked option
            this.classList.add('active');
            
            // Update hidden input value
            const type = this.getAttribute('data-type');
            userTypeInput.value = type;
            
            // Show/hide relevant fields
            toggleFormFields(type);
        });
    });
    
    // Toggle form fields based on user type
    function toggleFormFields(type) {
        const businessFields = document.querySelectorAll('.business-field');
        const farmerFields = document.querySelectorAll('.farmer-field');
        
        if (type === 'farmer') {
            businessFields.forEach(field => field.classList.add('hidden'));
            farmerFields.forEach(field => field.classList.remove('hidden'));
        } else {
            businessFields.forEach(field => field.classList.remove('hidden'));
            farmerFields.forEach(field => field.classList.add('hidden'));
        }
    }
    
    // Password strength checker
    const passwordInput = document.getElementById('password');
    const strengthBar = document.getElementById('strength-bar');
    const strengthText = document.getElementById('strength-text');
    
    if (passwordInput && strengthBar && strengthText) {
        passwordInput.addEventListener('input', function() {
            const password = this.value;
            let strength = 0;
            let color = '';
            let text = '';
            
            // Check password length
            if (password.length >= 8) strength += 25;
            
            // Check for lowercase letters
            if (/[a-z]/.test(password)) strength += 25;
            
            // Check for uppercase letters
            if (/[A-Z]/.test(password)) strength += 25;
            
            // Check for numbers
            if (/[0-9]/.test(password)) strength += 25;
            
            // Update strength bar and text
            strengthBar.style.width = strength + '%';
            
            if (strength < 50) {
                color = 'var(--error)';
                text = 'Weak';
            } else if (strength < 75) {
                color = 'var(--warning)';
                text = 'Fair';
            } else {
                color = 'var(--primary-green)';
                text = 'Strong';
            }
            
            strengthBar.style.backgroundColor = color;
            strengthText.textContent = text;
            strengthText.style.color = color;
        });
    }
    
    // Form submission with Flask backend
    const registerForm = document.getElementById('register-form');
    if (registerForm) {
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            // Validate form
            if (!validateForm(this)) {
                alert('Please fill in all required fields');
                return;
            }
            
            // Check if passwords match
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirm-password').value;
            
            if (password !== confirmPassword) {
                alert('Passwords do not match');
                return;
            }
            
            // Check if terms are accepted
            const termsAccepted = document.querySelector('input[name="terms"]').checked;
            if (!termsAccepted) {
                alert('Please accept the Terms of Service and Privacy Policy');
                return;
            }
            
            // Get form data
            const formData = new FormData(this);
            const registrationData = {
                email: formData.get('email'),
                password: formData.get('password'),
                first_name: formData.get('first-name'),
                last_name: formData.get('last-name'),
                phone: formData.get('phone') || '',
                user_type: formData.get('user-type'),
                location: formData.get('location') || '',
                business_name: formData.get('business-name') || '',
                farm_size: formData.get('farm-size') || '',
                newsletter: formData.get('newsletter') === 'on',
                source: 'web'
            };
            
            // Disable submit button
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.textContent;
            submitBtn.disabled = true;
            submitBtn.textContent = 'Creating Account...';
            
            try {
                // Send registration to Flask backend
                const response = await fetch(`${API_BASE_URL}/api/auth/register`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(registrationData)
                });
                
                const result = await response.json();
                
                if (response.status === 201) {
                    // Success - store token and user info
                    localStorage.setItem('authToken', result.token);
                    localStorage.setItem('currentUser', JSON.stringify(result.user));
                    localStorage.setItem('isLoggedIn', 'true');
                    localStorage.setItem('waitlistPosition', result.waitlist_position.toString());
                    
                    // Show success message
                    alert('✅ Registration successful! You have been added to our waitlist at position ' + result.waitlist_position + '.\n\n📧 Check your email for a confirmation message. We\'ll keep you updated before our launch!');
                    
                    // Redirect to waitlist page
                    window.location.href = 'waitlist.html';
                } else {
                    // Error response
                    alert('❌ Registration failed: ' + (result.error || 'Unknown error'));
                    submitBtn.disabled = false;
                    submitBtn.textContent = originalText;
                }
            } catch (error) {
                console.error('Registration error:', error);
                alert('❌ Cannot connect to server. Please check if Flask backend is running.');
                submitBtn.disabled = false;
                submitBtn.textContent = originalText;
            }
        });
    }
    
    // Helper function from main.js
    function validateForm(form) {
        const inputs = form.querySelectorAll('input[required], select[required], textarea[required]');
        let isValid = true;
        
        inputs.forEach(input => {
            if (!input.value.trim()) {
                isValid = false;
                input.style.borderColor = 'var(--error)';
            } else {
                input.style.borderColor = '';
            }
        });
        
        return isValid;
    }
});