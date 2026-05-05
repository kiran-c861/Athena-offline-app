// =============================================================================
// ATHENA — app.js (DIRECT GOOGLE OAUTH 2.0 VERSION)
// Razorpay ₹1 Payment + Download Unlock
// =============================================================================

// --- Configuration ---
const GOOGLE_CLIENT_ID = "238487632360-6jdnuar7vom0o5rc09la895la8r9tm2o.apps.googleusercontent.com";
const RAZORPAY_KEY = "rzp_test_SMfrxJ6Y6HiEQK";
const ATHENA_DOWNLOAD_URL = "https://YOUR-BUCKET.s3.amazonaws.com/release/ATHENA.exe";

// --- App State ---
let currentUser = null;
let isPaid = false;

// =============================================================================
// DOM Elements
// =============================================================================
const themeToggle      = document.getElementById('theme-toggle');
const authBtn          = document.getElementById('auth-btn');
const payBtn           = document.getElementById('pay-btn');
const signinInlineBtn  = document.getElementById('signin-inline-btn');
const preAuthMsg       = document.getElementById('pre-auth-msg');
const authSuccessMsg   = document.getElementById('auth-success-msg');
const downloadSection  = document.getElementById('download-container');
const userNameSpan     = document.getElementById('user-name');
const paymentIdDisplay = document.getElementById('payment-id-display');
const finalLink        = document.getElementById('final-download-link');

// =============================================================================
// THEME TOGGLE
// =============================================================================
themeToggle.addEventListener('click', () => {
    document.body.classList.toggle('dark-mode');
    const icon = themeToggle.querySelector('i');
    if (document.body.classList.contains('dark-mode')) {
        icon.className = 'fas fa-moon';
    } else {
        icon.className = 'fas fa-sun';
    }
});

// =============================================================================
// NAVBAR SCROLL EFFECT
// =============================================================================
window.addEventListener('scroll', () => {
    const nav = document.getElementById('navbar');
    nav.classList.toggle('scrolled', window.scrollY > 50);
});

// =============================================================================
// GOOGLE OAUTH 2.0 (Direct GSI)
// =============================================================================

// Callback after user logs in via Google
function handleCredentialResponse(response) {
    // Decode the JWT token to get user info
    const responsePayload = decodeJwtResponse(response.credential);
    
    currentUser = {
        name: responsePayload.name,
        email: responsePayload.email,
        picture: responsePayload.picture
    };

    updateUIForLoggedInUser();
    showToast("Signed in as " + currentUser.name, "success");
}

function decodeJwtResponse(token) {
    let base64Url = token.split('.')[1];
    let base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    let jsonPayload = decodeURIComponent(atob(base64).split('').map(function(c) {
        return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
    }).join(''));

    return JSON.parse(jsonPayload);
}

function updateUIForLoggedInUser() {
    authBtn.innerHTML = `<i class="fas fa-sign-out-alt"></i> Sign Out`;
    if (userNameSpan) userNameSpan.textContent = currentUser.name;
    preAuthMsg.style.display = 'none';
    
    if (!isPaid) {
        authSuccessMsg.style.display = 'block';
        downloadSection.style.display = 'none';
    }
}

// Global scope for the GSI callback
window.handleCredentialResponse = handleCredentialResponse;

// Initializing GSI
window.onload = function () {
    google.accounts.id.initialize({
        client_id: GOOGLE_CLIENT_ID,
        callback: handleCredentialResponse,
        auto_select: false,
        cancel_on_tap_outside: true
    });

    // Render the standard Google button in the placeholders
    renderGoogleButtons();
}

function renderGoogleButtons() {
    const options = { theme: 'outline', size: 'large', width: '100%' };
    
    // Render in the Payment Card placeholder
    if (document.getElementById('google-btn-container')) {
        google.accounts.id.renderButton(
            document.getElementById('google-btn-container'),
            options
        );
    }
}

// Sign In Button Click (Trigger Google login)
authBtn.addEventListener('click', () => {
    if (currentUser) {
        // Sign Out logic
        currentUser = null;
        sessionStorage.removeItem('athena_paid'); 
        authBtn.innerHTML = `<i class="fab fa-google"></i> Sign In`;
        preAuthMsg.style.display = 'block';
        authSuccessMsg.style.display = 'none';
        downloadSection.style.display = 'none';
        showToast("Signed out", "info");
    } else {
        try {
            // Trigger the Google Login Selector
            google.accounts.id.prompt((notification) => {
                if (notification.isNotDisplayed()) {
                    console.log("Prompt not displayed:", notification.getNotDisplayedReason());
                    // Fallback: If prompt is blocked/not showing, we can render the button again or alert
                    showToast("Please use the Google button in the download section.", "info");
                }
            });
        } catch (e) {
            console.error("Google Auth not ready yet:", e);
            showToast("Loading Google Auth... please wait.", "info");
        }
    }
});

// =============================================================================
// RAZORPAY PAYMENT
// =============================================================================
if (payBtn) {
    payBtn.addEventListener('click', () => {
        if (!currentUser) {
            showToast("Please sign in first.", "error");
            return;
        }

        const options = {
            key: RAZORPAY_KEY,
            amount: 100,           // in paise → ₹1.00
            currency: "INR",
            name: "ATHENA Project",
            description: "One-time unlock — ATHENA Offline Voice Assistant",
            handler: function (response) {
                handlePaymentSuccess(response.razorpay_payment_id);
            },
            prefill: {
                name: currentUser.name || "Guest",
                email: currentUser.email || ""
            },
            theme: {
                color: "#000000"
            }
        };

        const rzp = new Razorpay(options);
        rzp.open();
    });
}

function handlePaymentSuccess(paymentId) {
    isPaid = true;
    sessionStorage.setItem('athena_paid', 'true');
    sessionStorage.setItem('athena_payment_id', paymentId);

    authSuccessMsg.style.display = 'none';
    downloadSection.style.display  = 'block';
    if (paymentIdDisplay) paymentIdDisplay.textContent = paymentId;

    finalLink.href = ATHENA_DOWNLOAD_URL;
    finalLink.setAttribute('download', 'ATHENA.exe');

    showToast("Payment successful! Your download is ready 🎉", "success");
}

// Restore state from session
window.addEventListener('DOMContentLoaded', () => {
    if (sessionStorage.getItem('athena_paid') === 'true') {
        isPaid = true;
        authSuccessMsg.style.display = 'none';
        preAuthMsg.style.display = 'none';
        downloadSection.style.display  = 'block';
        if (paymentIdDisplay) paymentIdDisplay.textContent = sessionStorage.getItem('athena_payment_id');
        finalLink.href = ATHENA_DOWNLOAD_URL;
        finalLink.setAttribute('download', 'ATHENA.exe');
    }
});

// Toast Utility
function showToast(message, type = "info") {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.classList.add('visible'), 10);
    setTimeout(() => {
        toast.classList.remove('visible');
        setTimeout(() => toast.remove(), 400);
    }, 3500);
}
