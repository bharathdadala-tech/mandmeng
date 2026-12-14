document.addEventListener("DOMContentLoaded", () => {
  // 1. Mobile Navigation Drawer
  const drawer = document.getElementById("mobileDrawer");
  const openBtn = document.getElementById("mobileMenuBtn");
  const closeBtn = document.getElementById("mobileCloseBtn");

  if (drawer && openBtn && closeBtn) {
    const toggleDrawer = (show) => {
      drawer.classList.toggle("open", show);
      drawer.setAttribute("aria-hidden", String(!show));
      openBtn.setAttribute("aria-expanded", String(show));
    };
    openBtn.addEventListener("click", () => toggleDrawer(true));
    closeBtn.addEventListener("click", () => toggleDrawer(false));
    drawer.addEventListener("click", (e) => {
      if (e.target === drawer) toggleDrawer(false);
    });
  }

  // 2. Hero Carousel (7-second interval, pause on hover, swipe support)
  const hero = document.getElementById("heroCarousel");
  if (hero) {
    const slides = Array.from(hero.querySelectorAll(".hero-slide"));
    const dots = Array.from(hero.querySelectorAll(".hero-dot"));
    const prevBtn = document.getElementById("heroPrev");
    const nextBtn = document.getElementById("heroNext");
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let current = 0;
    let timer = null;

    const showSlide = (idx) => {
      if (!slides.length) return;
      current = (idx + slides.length) % slides.length;
      slides.forEach((s, i) => s.classList.toggle("active", i === current));
      dots.forEach((d, i) => d.classList.toggle("active", i === current));
    };

    const startTimer = () => {
      if (reducedMotion || slides.length < 2) return;
      stopTimer();
      timer = setInterval(() => showSlide(current + 1), 7000);
    };

    const stopTimer = () => {
      if (timer) clearInterval(timer);
      timer = null;
    };

    if (prevBtn) prevBtn.addEventListener("click", () => { showSlide(current - 1); startTimer(); });
    if (nextBtn) nextBtn.addEventListener("click", () => { showSlide(current + 1); startTimer(); });
    dots.forEach((dot, idx) => dot.addEventListener("click", () => { showSlide(idx); startTimer(); }));

    hero.addEventListener("mouseenter", stopTimer);
    hero.addEventListener("mouseleave", startTimer);

    // Touch swipe support
    let touchStartX = 0;
    hero.addEventListener("touchstart", (e) => {
      touchStartX = e.changedTouches[0].screenX;
    }, { passive: true });
    hero.addEventListener("touchend", (e) => {
      const diff = e.changedTouches[0].screenX - touchStartX;
      if (Math.abs(diff) > 45) {
        showSlide(diff > 0 ? current - 1 : current + 1);
        startTimer();
      }
    }, { passive: true });

    startTimer();
  }

  // 3. Subtle Count-Up Statistics
  const statEls = document.querySelectorAll("[data-count-target]");
  if (statEls.length && "IntersectionObserver" in window) {
    const observer = new IntersectionObserver((entries, obs) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        const el = entry.target;
        const target = parseInt(el.dataset.countTarget, 10);
        const prefix = el.dataset.countPrefix || "";
        const suffix = el.dataset.countSuffix || "";
        if (isNaN(target)) return;
        const duration = 1100;
        const start = performance.now();
        const step = (now) => {
          const progress = Math.min((now - start) / duration, 1);
          const val = Math.floor(progress * target);
          el.textContent = `${prefix}${val.toLocaleString()}${suffix}`;
          if (progress < 1) requestAnimationFrame(step);
          else el.textContent = `${prefix}${target.toLocaleString()}${suffix}`;
        };
        requestAnimationFrame(step);
        obs.unobserve(el);
      });
    }, { threshold: 0.35 });
    statEls.forEach((el) => observer.observe(el));
  }

  // 4. Interactive Services Tabs
  const tabBtns = document.querySelectorAll(".service-tab-btn");
  const panels = document.querySelectorAll(".service-panel");
  if (tabBtns.length && panels.length) {
    tabBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const targetSlug = btn.dataset.category;
        tabBtns.forEach((b) => b.classList.toggle("active", b === btn));
        panels.forEach((p) => p.classList.toggle("active", p.dataset.category === targetSlug));
      });
    });
  }

  // 5. Back to Top Button
  const topBtn = document.getElementById("backToTop");
  if (topBtn) {
    window.addEventListener("scroll", () => {
      topBtn.classList.toggle("visible", window.scrollY > 360);
    }, { passive: true });
    topBtn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
  }

  // 6. Enquiry Form Submission (AJAX + CSRF + Validation)
  const enquiryForm = document.getElementById("enquiryForm");
  if (enquiryForm) {
    enquiryForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const alertBox = document.getElementById("enquiryAlert");
      const submitBtn = enquiryForm.querySelector("button[type='submit']");
      const origText = submitBtn.textContent;

      alertBox.className = "alert";
      alertBox.textContent = "";

      const payload = {
        csrf_token: enquiryForm.querySelector("[name='csrf_token']").value,
        website_url: enquiryForm.querySelector("[name='website_url']").value,
        name: enquiryForm.querySelector("[name='name']").value.trim(),
        mobile: enquiryForm.querySelector("[name='mobile']").value.trim(),
        email: enquiryForm.querySelector("[name='email']").value.trim(),
        subject: enquiryForm.querySelector("[name='subject']").value.trim(),
        details: enquiryForm.querySelector("[name='details']").value.trim(),
      };

      submitBtn.disabled = true;
      submitBtn.textContent = "...";

      try {
        const res = await fetch("/api/enquiry", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": payload.csrf_token,
          },
          body: JSON.stringify(payload),
        });
        const data = await res.json();
        alertBox.textContent = data.message || "Request processed.";
        alertBox.classList.add("show", res.ok && data.ok ? "alert-success" : "alert-error");
        if (res.ok && data.ok) enquiryForm.reset();
      } catch (err) {
        alertBox.textContent = "Network error while submitting your enquiry. Please try again or call +97192225360.";
        alertBox.classList.add("show", "alert-error");
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = origText;
      }
    });
  }

  // 7. Career Application Form Submission (Multipart + Resume Validation)
  const careerForm = document.getElementById("careerForm");
  if (careerForm) {
    careerForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const alertBox = document.getElementById("careerAlert");
      const submitBtn = careerForm.querySelector("button[type='submit']");
      const origText = submitBtn.textContent;
      const csrf = careerForm.querySelector("[name='csrf_token']").value;

      alertBox.className = "alert";
      alertBox.textContent = "";
      submitBtn.disabled = true;
      submitBtn.textContent = "...";

      try {
        const formData = new FormData(careerForm);
        const res = await fetch("/api/career", {
          method: "POST",
          headers: { "X-CSRF-Token": csrf },
          body: formData,
        });
        const data = await res.json();
        alertBox.textContent = data.message || "Application processed.";
        alertBox.classList.add("show", res.ok && data.ok ? "alert-success" : "alert-error");
        if (res.ok && data.ok) careerForm.reset();
      } catch (err) {
        alertBox.textContent = "Upload failed. Please verify your PDF/DOCX file size and try again.";
        alertBox.classList.add("show", "alert-error");
      } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = origText;
      }
    });
  }
});
