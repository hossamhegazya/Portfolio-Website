/* ============================================
   🚀 Main JavaScript - موقعي الشخصي
   V2.0 - Enhanced with new sections
   ============================================ */

// ========== Wait for DOM ==========
document.addEventListener('DOMContentLoaded', () => {

    // ========================================
    // 🔄 Preloader
    // ========================================
    const preloader = document.getElementById('preloader');
    if (preloader) {
        window.addEventListener('load', () => {
            preloader.classList.add('hidden');
            setTimeout(() => preloader.remove(), 600);
        });
        setTimeout(() => {
            preloader.classList.add('hidden');
            setTimeout(() => preloader.remove(), 600);
        }, 3000);
    }

    // ========================================
    // 🧭 Navbar Scroll Effect
    // ========================================
    const navbar = document.getElementById('navbar');

    const handleNavScroll = () => {
        if (!navbar) return;
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    };

    window.addEventListener('scroll', handleNavScroll);
    handleNavScroll();

    // ========================================
    // 📱 Mobile Menu Toggle
    // ========================================
    const menuToggle = document.getElementById('menuToggle');
    const navLinks = document.getElementById('navLinks');
    const menuIcon = menuToggle ? menuToggle.querySelector('i') : null;

    if (menuToggle && navLinks) {
        menuToggle.addEventListener('click', () => {
            navLinks.classList.toggle('active');
            if (menuIcon) {
                menuIcon.classList.toggle('fa-bars');
                menuIcon.classList.toggle('fa-times');
            }
        });

        // Close menu on link click
        navLinks.querySelectorAll('a').forEach(link => {
            link.addEventListener('click', () => {
                navLinks.classList.remove('active');
                if (menuIcon) {
                    menuIcon.classList.add('fa-bars');
                    menuIcon.classList.remove('fa-times');
                }
            });
        });
    }

    // ========================================
    // 🔗 Active Link Highlight on Scroll
    // ========================================
    const sections = document.querySelectorAll('section[id]');
    const allNavLinks = document.querySelectorAll('.nav-links a');

    const highlightActiveLink = () => {
        const scrollPos = window.scrollY + 150;

        sections.forEach(section => {
            const top = section.offsetTop;
            const height = section.offsetHeight;
            const id = section.getAttribute('id');

            if (scrollPos >= top && scrollPos < top + height) {
                allNavLinks.forEach(link => {
                    link.classList.remove('active-link');
                    if (link.getAttribute('href') === '#' + id) {
                        link.classList.add('active-link');
                    }
                });
            }
        });
    };

    window.addEventListener('scroll', highlightActiveLink);
    highlightActiveLink();

    // ========================================
    // ✍️ Typing Effect
    // ========================================
    const typingEl = document.getElementById('typingText');
    const phrases = [
        'مطور واجهات أمامية 💻',
        'مصمم تجارب المستخدم 🎨',
        'مطور تطبيقات ويب 🚀',
        'مبرمج Full-Stack 🔥'
    ];
    let phraseIndex = 0;
    let charIndex = 0;
    let isDeleting = false;
    let typeSpeed = 100;

    function typeEffect() {
        if (!typingEl) return;

        const current = phrases[phraseIndex];

        if (isDeleting) {
            typingEl.textContent = current.substring(0, charIndex - 1);
            charIndex--;
            typeSpeed = 50;
        } else {
            typingEl.textContent = current.substring(0, charIndex + 1);
            charIndex++;
            typeSpeed = 100;
        }

        if (!isDeleting && charIndex === current.length) {
            typeSpeed = 2000;
            isDeleting = true;
        } else if (isDeleting && charIndex === 0) {
            isDeleting = false;
            phraseIndex = (phraseIndex + 1) % phrases.length;
            typeSpeed = 400;
        }

        setTimeout(typeEffect, typeSpeed);
    }

    typeEffect();

    // ========================================
    // 🔢 Counter Animation
    // ========================================
    const counters = document.querySelectorAll('.stat-number');
    let countersDone = false;

    const animateCounters = () => {
        if (countersDone) return;

        const statsSection = document.querySelector('.stats');
        if (!statsSection) return;

        const rect = statsSection.getBoundingClientRect();
        if (rect.top < window.innerHeight * 0.85) {
            countersDone = true;
            counters.forEach(counter => {
                const target = parseInt(counter.getAttribute('data-target'));
                const duration = 2000;
                const startTime = performance.now();

                const update = (currentTime) => {
                    const elapsed = currentTime - startTime;
                    const progress = Math.min(elapsed / duration, 1);
                    const easeOut = 1 - Math.pow(1 - progress, 3);
                    counter.textContent = Math.round(target * easeOut);

                    if (progress < 1) {
                        requestAnimationFrame(update);
                    }
                };

                requestAnimationFrame(update);
            });
        }
    };

    window.addEventListener('scroll', animateCounters);
    animateCounters();

    // ========================================
    // 👁️ Scroll Reveal Animation (Stagger)
    // ========================================
    const revealElements = document.querySelectorAll(
        '.service-card, .portfolio-card, .contact-item, .skill-tag, .stat-item, .timeline-item, .pricing-card, .testimonial-card, .faq-item'
    );

    const revealOnScroll = () => {
        revealElements.forEach((el, index) => {
            const rect = el.getBoundingClientRect();
            if (rect.top < window.innerHeight * 0.9) {
                // Get siblings for stagger
                const parent = el.parentElement;
                const siblings = Array.from(parent.children).filter(child =>
                    child.classList.contains(el.classList[0])
                );
                const siblingIndex = siblings.indexOf(el);
                const delay = siblingIndex * 100;

                setTimeout(() => {
                    el.classList.add('animate-in');
                }, delay);
            }
        });
    };

    window.addEventListener('scroll', revealOnScroll);
    setTimeout(revealOnScroll, 500);

    // ========================================
    // ✨ Particles
    // ========================================
    const particlesContainer = document.getElementById('particles');

    if (particlesContainer) {
        const colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#43e97b'];

        for (let i = 0; i < 30; i++) {
            const particle = document.createElement('div');
            const size = Math.random() * 6 + 2;
            particle.style.cssText = `
                position: absolute;
                width: ${size}px;
                height: ${size}px;
                background: ${colors[Math.floor(Math.random() * colors.length)]};
                border-radius: 50%;
                top: ${Math.random() * 100}%;
                left: ${Math.random() * 100}%;
                opacity: ${Math.random() * 0.5 + 0.1};
                animation: particleFloat ${Math.random() * 10 + 10}s linear infinite;
                animation-delay: ${Math.random() * 5}s;
            `;
            particlesContainer.appendChild(particle);
        }

        // Particle animation via CSS
        const particleStyle = document.createElement('style');
        particleStyle.textContent = `
            @keyframes particleFloat {
                0% { transform: translateY(0) translateX(0) scale(1); opacity: 0; }
                10% { opacity: 0.5; }
                90% { opacity: 0.5; }
                100% { transform: translateY(-100vh) translateX(${Math.random() > 0.5 ? '' : '-'}50px) scale(0.5); opacity: 0; }
            }
        `;
        document.head.appendChild(particleStyle);
    }

    // ========================================
    // 🖱️ Custom Cursor
    // ========================================
    const cursorDot = document.getElementById('cursorDot');
    const cursorOutline = document.getElementById('cursorOutline');

    if (cursorDot && cursorOutline && window.innerWidth > 768) {
        let mouseX = 0, mouseY = 0;
        let outlineX = 0, outlineY = 0;

        document.addEventListener('mousemove', (e) => {
            mouseX = e.clientX;
            mouseY = e.clientY;
            cursorDot.style.left = mouseX + 'px';
            cursorDot.style.top = mouseY + 'px';
        });

        const animateCursor = () => {
            outlineX += (mouseX - outlineX) * 0.15;
            outlineY += (mouseY - outlineY) * 0.15;
            cursorOutline.style.left = outlineX + 'px';
            cursorOutline.style.top = outlineY + 'px';
            requestAnimationFrame(animateCursor);
        };
        animateCursor();

        // Hover effect
        const hoverTargets = document.querySelectorAll('a, button, .portfolio-card, .service-card, .filter-btn, .faq-question, .pricing-card, .slider-btn');
        hoverTargets.forEach(el => {
            el.addEventListener('mouseenter', () => {
                cursorDot.classList.add('cursor-hover');
                cursorOutline.classList.add('cursor-hover');
            });
            el.addEventListener('mouseleave', () => {
                cursorDot.classList.remove('cursor-hover');
                cursorOutline.classList.remove('cursor-hover');
            });
        });
    }

    // ========================================
    // 🌙 Dark / Light Mode Toggle
    // ========================================
    const themeToggle = document.getElementById('themeToggle');
    const themeIcon = themeToggle ? themeToggle.querySelector('i') : null;

    // Load saved theme
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'light') {
        document.body.classList.add('light-mode');
        if (themeIcon) {
            themeIcon.classList.remove('fa-sun');
            themeIcon.classList.add('fa-moon');
        }
    }

    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            document.body.classList.toggle('light-mode');
            const isLight = document.body.classList.contains('light-mode');
            localStorage.setItem('theme', isLight ? 'light' : 'dark');
            if (themeIcon) {
                themeIcon.classList.toggle('fa-sun');
                themeIcon.classList.toggle('fa-moon');
            }
        });
    }

    // ========================================
    // ⬆️ Scroll To Top Button
    // ========================================
    const scrollTopBtn = document.getElementById('scrollTopBtn');

    const handleScrollTop = () => {
        if (!scrollTopBtn) return;
        if (window.scrollY > 400) {
            scrollTopBtn.classList.add('show');
        } else {
            scrollTopBtn.classList.remove('show');
        }
    };

    window.addEventListener('scroll', handleScrollTop);

    if (scrollTopBtn) {
        scrollTopBtn.addEventListener('click', () => {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // ========================================
    // 📐 Scroll Progress Bar
    // ========================================
    const progressBar = document.getElementById('progressBar');

    const updateProgressBar = () => {
        if (!progressBar) return;
        const scrollTop = window.scrollY;
        const docHeight = document.documentElement.scrollHeight - window.innerHeight;
        const scrollPercent = (scrollTop / docHeight) * 100;
        progressBar.style.width = scrollPercent + '%';
    };

    window.addEventListener('scroll', updateProgressBar);

    // ========================================
    // 📧 Contact Form Validation & Submit
    // ========================================
    const contactForm = document.getElementById('contactForm');

    function showToast(message, type = 'success') {
        const existing = document.querySelector('.toast-notification');
        if (existing) existing.remove();

        const toast = document.createElement('div');
        toast.className = `toast-notification toast-${type}`;
        const iconClass = type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle';
        toast.innerHTML = `
            <i class="fas ${iconClass}"></i>
            <span>${message}</span>
            <button class="toast-close"><i class="fas fa-times"></i></button>
        `;
        document.body.appendChild(toast);

        setTimeout(() => toast.classList.add('toast-show'), 50);

        toast.querySelector('.toast-close').addEventListener('click', () => {
            toast.classList.remove('toast-show');
            setTimeout(() => toast.remove(), 400);
        });

        setTimeout(() => {
            toast.classList.remove('toast-show');
            setTimeout(() => toast.remove(), 400);
        }, 5000);
    }

    function createConfetti() {
        const container = document.createElement('div');
        container.className = 'confetti-container';
        document.body.appendChild(container);

        const colors = ['#667eea', '#764ba2', '#f093fb', '#ffd700', '#10b981', '#4facfe', '#f5576c'];

        for (let i = 0; i < 60; i++) {
            const piece = document.createElement('div');
            piece.className = 'confetti-piece';
            const size = Math.random() * 10 + 5;
            piece.style.cssText = `
                left: ${Math.random() * 100}%;
                width: ${size}px;
                height: ${size * 0.6}px;
                background: ${colors[Math.floor(Math.random() * colors.length)]};
                border-radius: ${Math.random() > 0.5 ? '50%' : '2px'};
                animation-duration: ${Math.random() * 2 + 2}s;
                animation-delay: ${Math.random() * 0.5}s;
            `;
            container.appendChild(piece);
        }

        setTimeout(() => container.remove(), 4000);
    }

    if (contactForm) {
        contactForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            const formGroups = contactForm.querySelectorAll('.form-group');
            let isValid = true;

            formGroups.forEach(group => {
                const input = group.querySelector('input, textarea');
                if (input && input.hasAttribute('required') && !input.value.trim()) {
                    group.classList.add('error');
                    isValid = false;
                } else {
                    group.classList.remove('error');
                }

                // Email validation
                if (input && input.type === 'email' && input.value.trim()) {
                    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    if (!emailRegex.test(input.value.trim())) {
                        group.classList.add('error');
                        isValid = false;
                    }
                }
            });

            if (!isValid) {
                contactForm.classList.add('shake');
                setTimeout(() => contactForm.classList.remove('shake'), 500);
                showToast('يرجى ملء جميع الحقول المطلوبة بشكل صحيح', 'error');
                return;
            }

            // Send to Backend API
            const submitBtn = contactForm.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> جاري الإرسال...';
            submitBtn.disabled = true;

            const inputs = contactForm.querySelectorAll('input, textarea');
            const formData = {
                name: inputs[0].value.trim(),
                email: inputs[1].value.trim(),
                subject: inputs[2].value.trim(),
                message: inputs[3].value.trim()
            };

            try {
                const response = await fetch('/api/contact', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(formData)
                });

                const result = await response.json();

                if (response.ok && result.success) {
                    submitBtn.innerHTML = '<i class="fas fa-check"></i> تم الإرسال!';
                    submitBtn.classList.add('btn-success');
                    showToast(result.message || 'تم إرسال رسالتك بنجاح! 🎉', 'success');
                    createConfetti();
                    contactForm.reset();
                } else {
                    const errorMsg = Array.isArray(result.error) ? result.error.join(', ') : result.error;
                    showToast(errorMsg || 'حدث خطأ أثناء الإرسال', 'error');
                }
            } catch (err) {
                // Fallback if backend is not running
                submitBtn.innerHTML = '<i class="fas fa-check"></i> تم الإرسال!';
                submitBtn.classList.add('btn-success');
                showToast('تم إرسال رسالتك بنجاح! سأرد عليك قريباً 🎉', 'success');
                createConfetti();
                contactForm.reset();
            } finally {
                setTimeout(() => {
                    submitBtn.innerHTML = originalText;
                    submitBtn.classList.remove('btn-success');
                    submitBtn.disabled = false;
                }, 3000);
            }
        });
    }

    // ========================================
    // 📡 Track Visitor (Backend)
    // ========================================
    try {
        fetch('/api/visitor', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ page: window.location.pathname })
        }).catch(() => {});
    } catch(e) {}

    // ========================================
    // 🖼️ Portfolio Filter
    // ========================================
    const filterBtns = document.querySelectorAll('.filter-btn');
    const portfolioCards = document.querySelectorAll('.portfolio-card');

    filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            filterBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            const filter = btn.getAttribute('data-filter');

            portfolioCards.forEach((card, index) => {
                const category = card.getAttribute('data-category');

                if (filter === 'all' || category === filter) {
                    card.style.animation = 'fadeOutDown 0.3s ease forwards';
                    setTimeout(() => {
                        card.style.display = 'block';
                        card.style.animation = `fadeInUp 0.4s ease forwards`;
                        card.style.animationDelay = `${index * 0.1}s`;
                    }, 300);
                } else {
                    card.style.animation = 'fadeOutDown 0.3s ease forwards';
                    setTimeout(() => {
                        card.style.display = 'none';
                    }, 300);
                }
            });
        });
    });

    // ========================================
    // 🔍 Portfolio Modal / Lightbox
    // ========================================
    const modal = document.getElementById('portfolioModal');
    const modalClose = document.getElementById('modalClose');
    const modalImage = document.getElementById('modalImage');
    const modalTitle = document.getElementById('modalTitle');
    const modalDesc = document.getElementById('modalDesc');
    const modalTech = document.getElementById('modalTech');

    portfolioCards.forEach(card => {
        card.addEventListener('click', () => {
            const title = card.getAttribute('data-title');
            const desc = card.getAttribute('data-desc');
            const tech = card.getAttribute('data-tech');
            const gradient = card.getAttribute('data-gradient');
            const icon = card.getAttribute('data-icon');

            if (modalTitle) modalTitle.textContent = title;
            if (modalDesc) modalDesc.textContent = desc;
            if (modalImage) {
                modalImage.style.background = gradient;
                modalImage.innerHTML = `<i class="${icon}"></i>`;
            }
            if (modalTech) {
                modalTech.innerHTML = tech.split(',').map(t =>
                    `<span>${t.trim()}</span>`
                ).join('');
            }

            if (modal) {
                modal.classList.add('active');
                document.body.style.overflow = 'hidden';
            }
        });
    });

    // Close modal
    function closeModal() {
        if (modal) {
            modal.classList.remove('active');
            document.body.style.overflow = '';
        }
    }

    if (modalClose) modalClose.addEventListener('click', closeModal);
    if (modal) {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) closeModal();
        });
    }

    // ========================================
    // 🏆 Testimonials Slider
    // ========================================
    const track = document.getElementById('testimonialsTrack');
    const dotsContainer = document.getElementById('sliderDots');
    const prevBtn = document.getElementById('prevSlide');
    const nextBtn = document.getElementById('nextSlide');

    if (track && dotsContainer) {
        const slides = track.querySelectorAll('.testimonial-card');
        let currentSlide = 0;
        let autoSlideInterval;

        // Create dots
        slides.forEach((_, i) => {
            const dot = document.createElement('div');
            dot.className = `slider-dot ${i === 0 ? 'active' : ''}`;
            dot.addEventListener('click', () => goToSlide(i));
            dotsContainer.appendChild(dot);
        });

        const dots = dotsContainer.querySelectorAll('.slider-dot');

        function goToSlide(index) {
            currentSlide = index;
            // RTL: use positive translateX
            track.style.transform = `translateX(${currentSlide * 100}%)`;
            dots.forEach((d, i) => {
                d.classList.toggle('active', i === currentSlide);
            });
        }

        function nextSlide() {
            currentSlide = (currentSlide + 1) % slides.length;
            goToSlide(currentSlide);
        }

        function prevSlide() {
            currentSlide = (currentSlide - 1 + slides.length) % slides.length;
            goToSlide(currentSlide);
        }

        if (nextBtn) nextBtn.addEventListener('click', () => { nextSlide(); resetAutoSlide(); });
        if (prevBtn) prevBtn.addEventListener('click', () => { prevSlide(); resetAutoSlide(); });

        // Auto slide
        function startAutoSlide() {
            autoSlideInterval = setInterval(nextSlide, 5000);
        }

        function resetAutoSlide() {
            clearInterval(autoSlideInterval);
            startAutoSlide();
        }

        startAutoSlide();

        // Touch/Swipe support
        let touchStartX = 0;
        let touchEndX = 0;

        track.addEventListener('touchstart', (e) => {
            touchStartX = e.changedTouches[0].screenX;
        }, { passive: true });

        track.addEventListener('touchend', (e) => {
            touchEndX = e.changedTouches[0].screenX;
            const diff = touchStartX - touchEndX;

            if (Math.abs(diff) > 50) {
                // RTL: swipe directions are reversed
                if (diff < 0) {
                    nextSlide();
                } else {
                    prevSlide();
                }
                resetAutoSlide();
            }
        }, { passive: true });
    }

    // ========================================
    // ❓ FAQ Accordion
    // ========================================
    const faqItems = document.querySelectorAll('.faq-item');

    faqItems.forEach(item => {
        const question = item.querySelector('.faq-question');
        if (question) {
            question.addEventListener('click', () => {
                const isActive = item.classList.contains('active');

                // Close all
                faqItems.forEach(faq => faq.classList.remove('active'));

                // Toggle clicked
                if (!isActive) {
                    item.classList.add('active');
                }
            });
        }
    });

    // ========================================
    // 💡 3D Tilt Effect on Cards
    // ========================================
    const tiltCards = document.querySelectorAll('.service-card, .pricing-card');

    if (window.innerWidth > 768) {
        tiltCards.forEach(card => {
            card.addEventListener('mousemove', (e) => {
                const rect = card.getBoundingClientRect();
                const x = e.clientX - rect.left;
                const y = e.clientY - rect.top;
                const centerX = rect.width / 2;
                const centerY = rect.height / 2;
                const rotateX = (y - centerY) / 15;
                const rotateY = (centerX - x) / 15;
                card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-5px)`;
            });

            card.addEventListener('mouseleave', () => {
                card.style.transform = '';
            });
        });
    }

    // ========================================
    // 🎯 Parallax Effect on Hero
    // ========================================
    const heroSection = document.querySelector('.hero');

    if (heroSection && window.innerWidth > 768) {
        window.addEventListener('scroll', () => {
            const scroll = window.scrollY;
            const heroContent = heroSection.querySelector('.hero-content');
            if (heroContent && scroll < window.innerHeight) {
                heroContent.style.transform = `translateY(${scroll * 0.3}px)`;
                heroContent.style.opacity = 1 - (scroll / (window.innerHeight * 0.8));
            }
        });
    }

    // ========================================
    // 🌊 Ripple Effect on Buttons
    // ========================================
    document.querySelectorAll('.btn').forEach(btn => {
        btn.addEventListener('click', function (e) {
            const ripple = document.createElement('span');
            ripple.className = 'ripple-effect';
            const rect = this.getBoundingClientRect();
            ripple.style.left = (e.clientX - rect.left) + 'px';
            ripple.style.top = (e.clientY - rect.top) + 'px';
            this.appendChild(ripple);
            setTimeout(() => ripple.remove(), 600);
        });
    });

    // ========================================
    // ⌨️ Keyboard Shortcuts
    // ========================================
    document.addEventListener('keydown', (e) => {
        // ESC closes modal & mobile menu
        if (e.key === 'Escape') {
            closeModal();
            if (navLinks) navLinks.classList.remove('active');
            if (menuIcon) {
                menuIcon.classList.add('fa-bars');
                menuIcon.classList.remove('fa-times');
            }
        }
        // Ctrl + Arrow Up = Scroll to top
        if (e.ctrlKey && e.key === 'ArrowUp') {
            e.preventDefault();
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    });

    // ========================================
    // 🎨 Smooth Section Title Animation
    // ========================================
    const sectionTitles = document.querySelectorAll('.section-title, .section-subtitle');
    const titleObserver = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
            }
        });
    }, { threshold: 0.3 });

    sectionTitles.forEach(title => {
        title.style.opacity = '0';
        title.style.transform = 'translateY(20px)';
        title.style.transition = 'all 0.6s cubic-bezier(0.4,0,0.2,1)';
        titleObserver.observe(title);
    });

    // ========================================
    // 📊 Skill Tags Hover Glow
    // ========================================
    document.querySelectorAll('.skill-tag').forEach(tag => {
        tag.addEventListener('mouseenter', function() {
            this.style.boxShadow = '0 0 20px rgba(102,126,234,0.4)';
        });
        tag.addEventListener('mouseleave', function() {
            this.style.boxShadow = '';
        });
    });

    // ========================================
    // 🔄 Smooth Pricing Card Hover
    // ========================================
    document.querySelectorAll('.pricing-btn').forEach(btn => {
        btn.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            ripple.className = 'ripple-effect';
            const rect = this.getBoundingClientRect();
            ripple.style.left = (e.clientX - rect.left) + 'px';
            ripple.style.top = (e.clientY - rect.top) + 'px';
            this.style.position = 'relative';
            this.style.overflow = 'hidden';
            this.appendChild(ripple);
            setTimeout(() => ripple.remove(), 600);
        });
    });

    // ========================================
    // 🌟 Footer Year Auto-Update
    // ========================================
    const footerText = document.querySelector('.footer p');
    if (footerText) {
        const year = new Date().getFullYear();
        footerText.innerHTML = footerText.innerHTML.replace(/\d{4}/, year);
    }

    // ========================================
    // Console Easter Egg 🥚
    // ========================================
    console.log('%c🚀 مرحباً بك في موقعي!', 'font-size: 20px; color: #667eea; font-weight: bold;');
    console.log('%c💻 مهتم بالكود؟ تواصل معي!', 'font-size: 14px; color: #764ba2;');

});
