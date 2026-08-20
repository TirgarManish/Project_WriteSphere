// Global Helper for CSRF Token
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
window.getCookie = getCookie;

document.addEventListener("DOMContentLoaded", function() {
    // 1. Remove Page Loader
    const loader = document.getElementById('page-loader');
    if (loader) {
        setTimeout(() => {
            loader.style.opacity = '0';
            setTimeout(() => loader.remove(), 500);
        }, 300); // Slight delay for smooth effect
    }

    // 2. Initialize Bootstrap Toasts and Auto-Hide
    const toastElList = [].slice.call(document.querySelectorAll('.toast'));
    const toastList = toastElList.map(function(toastEl) {
        return new bootstrap.Toast(toastEl, { delay: 5000 });
    });
    toastList.forEach(toast => toast.show());

    // 3. Image Preview Before Upload
    const imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
    imageInputs.forEach(input => {
        input.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                // Find or create preview image element
                let previewContainer = this.parentElement.querySelector('.img-preview');
                if (!previewContainer) {
                    previewContainer = document.createElement('img');
                    previewContainer.className = 'img-preview shadow-sm mt-3';
                    this.parentElement.appendChild(previewContainer);
                }
                const reader = new FileReader();
                reader.onload = function(e) {
                    previewContainer.src = e.target.result;
                    previewContainer.style.display = 'block';
                }
                reader.readAsDataURL(file);
            }
        });
    });

    // 4. Character Counter for Textareas
    const textareas = document.querySelectorAll('textarea[maxlength]');
    textareas.forEach(textarea => {
        const maxLength = textarea.getAttribute('maxlength');
        const counter = document.createElement('div');
        counter.className = 'character-count';
        counter.innerText = `${textarea.value.length} / ${maxLength}`;
        textarea.parentElement.appendChild(counter);

        textarea.addEventListener('input', function() {
            counter.innerText = `${this.value.length} / ${maxLength}`;
            if (this.value.length >= maxLength) {
                counter.classList.add('text-danger');
            } else {
                counter.classList.remove('text-danger');
            }
        });
    });

    // 5. Copy Link Button
    const copyBtns = document.querySelectorAll('.copy-link-btn');
    copyBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const link = this.getAttribute('data-link') || window.location.href;
            navigator.clipboard.writeText(link).then(() => {
                const originalHtml = this.innerHTML;
                this.innerHTML = '<i class="bi bi-check2"></i> Copied!';
                this.classList.replace('btn-outline-secondary', 'btn-success');
                setTimeout(() => {
                    this.innerHTML = originalHtml;
                    this.classList.replace('btn-success', 'btn-outline-secondary');
                }, 2000);
            });
        });
    });

    // 6. Password Show/Hide Toggle
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(input => {
        // Create wrapper and toggle button
        const wrapper = document.createElement('div');
        wrapper.className = 'position-relative';
        input.parentNode.insertBefore(wrapper, input);
        wrapper.appendChild(input);

        const toggleBtn = document.createElement('button');
        toggleBtn.type = 'button';
        toggleBtn.className = 'btn btn-sm position-absolute top-50 end-0 translate-middle-y me-2 text-muted';
        toggleBtn.style.border = 'none';
        toggleBtn.style.background = 'transparent';
        toggleBtn.innerHTML = '<i class="bi bi-eye"></i>';
        
        toggleBtn.addEventListener('click', function() {
            if (input.type === 'password') {
                input.type = 'text';
                this.innerHTML = '<i class="bi bi-eye-slash"></i>';
            } else {
                input.type = 'password';
                this.innerHTML = '<i class="bi bi-eye"></i>';
            }
        });
        wrapper.appendChild(toggleBtn);
    });

    // 7. Advanced Real-Time Form Validation Engine
    const forms = document.querySelectorAll('.needs-validation');
    
    forms.forEach(form => {
        // Prevent default submission if invalid
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);

        // Real-time validation on input/blur
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('input', () => validateInput(input));
            input.addEventListener('blur', () => validateInput(input));
        });
    });

    function validateInput(input) {
        // Remove existing feedback text from custom checks
        let container = input.parentElement;
        let existingFeedback = container.querySelector('.dynamic-feedback');
        if (existingFeedback) existingFeedback.remove();
        
        let isValid = true;
        let errorMsg = '';

        // Check native HTML5 constraints first (required, minlength, type="email", etc.)
        if (!input.checkValidity()) {
            isValid = false;
            if (input.validity.valueMissing) errorMsg = 'This field is required.';
            else if (input.validity.typeMismatch) errorMsg = 'Please enter a valid value.';
            else if (input.validity.tooShort) errorMsg = `Minimum ${input.getAttribute('minlength')} characters required.`;
            else if (input.validity.patternMismatch) errorMsg = 'Invalid format.';
            else errorMsg = input.validationMessage;
        }

        // Custom validation: Password match
        if (input.name === 'confirm_password') {
            const passwordField = input.closest('form').querySelector('input[name="password"]');
            if (passwordField && input.value !== passwordField.value) {
                isValid = false;
                errorMsg = 'Passwords do not match.';
                input.setCustomValidity(errorMsg);
            } else {
                input.setCustomValidity('');
            }
        }

        // Apply classes
        if (isValid) {
            input.classList.remove('is-invalid');
            input.classList.add('is-valid');
        } else {
            input.classList.remove('is-valid');
            input.classList.add('is-invalid');
            
            // Add custom error message
            const feedback = document.createElement('div');
            feedback.className = 'invalid-feedback dynamic-feedback';
            feedback.innerText = errorMsg;
            feedback.style.display = 'block';
            input.parentElement.appendChild(feedback);
        }
    }

    // 8. Button Ripple Effect
    const buttons = document.querySelectorAll('.btn');
    buttons.forEach(btn => {
        btn.addEventListener('click', function(e) {
            let x = e.clientX - e.target.getBoundingClientRect().left;
            let y = e.clientY - e.target.getBoundingClientRect().top;
            
            let ripples = document.createElement('span');
            ripples.style.left = x + 'px';
            ripples.style.top = y + 'px';
            ripples.classList.add('ripple');
            this.appendChild(ripples);
            
            setTimeout(() => {
                ripples.remove();
            }, 600);
        });
    });
    // 9. AJAX Global Helper and Toggles
    const ajaxToggles = document.querySelectorAll('.ajax-toggle');
    ajaxToggles.forEach(toggle => {
        toggle.addEventListener('click', function(e) {
            e.preventDefault();
            const url = this.getAttribute('href');
            const csrftoken = getCookie('csrftoken');
            
            // Add loading state to button
            const originalHtml = this.innerHTML;
            this.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>';
            this.style.pointerEvents = 'none';

            fetch(url, {
                method: 'POST',
                headers: {
                    'X-Requested-With': 'XMLHttpRequest',
                    'X-CSRFToken': csrftoken,
                    'Accept': 'application/json'
                }
            })
            .then(response => response.json())
            .then(data => {
                this.style.pointerEvents = 'auto';
                if (data.success) {
                    // Update UI dynamically based on the action
                    if (data.is_liked !== undefined) {
                        this.innerHTML = data.is_liked ? `<i class="bi bi-heart-fill"></i> Liked <span class="ms-1 border-start ps-2 border-danger">${data.count}</span>` : `<i class="bi bi-heart"></i> Like <span class="ms-1 border-start ps-2 border-danger">${data.count}</span>`;
                    } else if (data.is_bookmarked !== undefined) {
                        this.innerHTML = data.is_bookmarked ? `<i class="bi bi-bookmark-fill"></i> Saved` : `<i class="bi bi-bookmark"></i> Save`;
                    } else if (data.is_following !== undefined) {
                        this.innerHTML = data.is_following ? `<i class="bi bi-person-dash"></i> Unfollow` : `<i class="bi bi-person-plus"></i> Follow Author`;
                    } else {
                        this.innerHTML = originalHtml;
                    }
                    
                    // Show beautiful toast
                    showToast('success', data.message);
                } else {
                    this.innerHTML = originalHtml;
                    showToast('danger', data.error || 'Something went wrong.');
                }
            })
            .catch(error => {
                this.style.pointerEvents = 'auto';
                this.innerHTML = originalHtml;
                showToast('danger', 'Network error.');
            });
        });
    });

    // Helper to programmatically show toasts
    window.showToast = function(type, message) {
        const container = document.querySelector('.toast-container');
        if (!container) return;
        
        let icon = type === 'success' ? 'bi-check-circle-fill' : type === 'danger' ? 'bi-exclamation-triangle-fill' : 'bi-info-circle-fill';
        const toastHtml = `
            <div class="toast align-items-center text-bg-${type} border-0 shadow" role="alert" aria-live="assertive" aria-atomic="true">
                <div class="d-flex">
                    <div class="toast-body fw-bold">
                        <i class="bi ${icon}"></i> ${message}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close"></button>
                </div>
            </div>
        `;
        container.insertAdjacentHTML('beforeend', toastHtml);
        const newToastEl = container.lastElementChild;
        const bsToast = new bootstrap.Toast(newToastEl, { delay: 5000 });
        bsToast.show();
        
        newToastEl.addEventListener('hidden.bs.toast', () => {
            newToastEl.remove();
        });
    }

});
