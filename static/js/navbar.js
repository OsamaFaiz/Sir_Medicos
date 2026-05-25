// SIR MEDICOSE - Navbar Toggle for Mobile
// Hamburger menu functionality

document.addEventListener('DOMContentLoaded', function () {
    const navbarContainer = document.querySelector('.navbar-container');
    const navbarMenu = document.querySelector('.navbar-menu');
    if (!navbarContainer || !navbarMenu) return;

    // Always create toggle button (CSS handles visibility)
    let navbarToggle = document.querySelector('.navbar-toggle');
    if (!navbarToggle) {
        navbarToggle = document.createElement('button');
        navbarToggle.className = 'navbar-toggle';
        navbarToggle.setAttribute('aria-label', 'Toggle navigation');
        navbarToggle.innerHTML = '<span></span><span></span><span></span>';
        const navbarBrand = document.querySelector('.navbar-brand');
        if (navbarBrand) {
            navbarBrand.parentNode.insertBefore(navbarToggle, navbarBrand.nextSibling);
        }
    }

    // Toggle menu on click
    navbarToggle.addEventListener('click', function (e) {
        e.stopPropagation();
        this.classList.toggle('active');
        navbarMenu.classList.toggle('active');
    });

    // Close menu when clicking outside
    document.addEventListener('click', function (event) {
        if (!navbarContainer.contains(event.target) && navbarMenu.classList.contains('active')) {
            navbarToggle.classList.remove('active');
            navbarMenu.classList.remove('active');
        }
    });

    // Close menu when clicking a link
    navbarMenu.querySelectorAll('.navbar-link').forEach(function (link) {
        link.addEventListener('click', function () {
            navbarToggle.classList.remove('active');
            navbarMenu.classList.remove('active');
        });
    });

    // Handle resize: clear active state on desktop
    window.addEventListener('resize', function () {
        if (window.innerWidth > 768) {
            navbarToggle.classList.remove('active');
            navbarMenu.classList.remove('active');
        }
    });
});
