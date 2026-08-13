/* static/js/main.js */

document.addEventListener("DOMContentLoaded", () => {

    // 1. Floating 24/7 Support Menu Toggle
    const supportBtn = document.getElementById('supportBtn');
    const supportMenu = document.getElementById('supportMenu');

    if (supportBtn && supportMenu) {
        supportBtn.addEventListener('click', function(e) {
            e.stopPropagation(); // Prevents click from bubbling up
            supportMenu.classList.toggle('show');
        });

        // Close the menu if clicked outside
        document.addEventListener('click', function(e) {
            if (!supportBtn.contains(e.target) && !supportMenu.contains(e.target)) {
                supportMenu.classList.remove('show');
            }
        });
    }

    // 2. Animated Counters for Landing Page
    const counters = document.querySelectorAll('.counter-value');
    if (counters.length > 0) {
        const speed = 200; // Lower number means faster counting

        const animateCounters = () => {
            counters.forEach(counter => {
                const updateCount = () => {
                    const target = +counter.getAttribute('data-target');
                    const count = +counter.innerText;

                    // Calculate increment based on target and speed
                    const inc = target / speed;

                    if (count < target) {
                        counter.innerText = Math.ceil(count + inc);
                        setTimeout(updateCount, 15);
                    } else {
                        counter.innerText = target;
                    }
                };
                updateCount();
            });
        };

        // Use Intersection Observer to trigger animation when scrolled into view
        const observer = new IntersectionObserver((entries) => {
            if(entries[0].isIntersecting) {
                animateCounters();
                observer.disconnect(); // Stop observing once animated
            }
        }, { threshold: 0.5 }); // Trigger when 50% of the section is visible

        const counterSection = document.querySelector('.counters-section');
        if (counterSection) {
            observer.observe(counterSection);
        }
    }

    // 3. Optional: Initialize Bootstrap Tooltips if needed anywhere
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    const tooltipList = [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl));
});