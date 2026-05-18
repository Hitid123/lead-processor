document.addEventListener("DOMContentLoaded", () => {
    initButtonRipple();
    initProgressBar();
    initCursorGlow();
    initMagneticButtons();
    initTiltCards();
    initModal();
    initFaq();
    initLeadForms();
    initFocusFilters();
    initRevealObserver();
  
    if (window.gsap && window.ScrollTrigger && window.innerWidth > 900) {
      gsap.registerPlugin(ScrollTrigger);
      initHomeScene();
      initHorizontalScroller();
    }
  });
  
  function initButtonRipple() {
    document.querySelectorAll(".btn").forEach((btn) => {
      btn.addEventListener("pointermove", (e) => {
        const rect = btn.getBoundingClientRect();
        btn.style.setProperty("--rx", `${e.clientX - rect.left}px`);
        btn.style.setProperty("--ry", `${e.clientY - rect.top}px`);
      });
    });
  }
  
  function initProgressBar() {
    const bar = document.querySelector(".progress-bar");
    if (!bar) return;
  
    const update = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const progress = max > 0 ? (window.scrollY / max) * 100 : 0;
      bar.style.width = `${progress}%`;
    };
  
    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
  }
  
  function initCursorGlow() {
    const glow = document.querySelector(".cursor-glow");
    if (!glow || window.matchMedia("(max-width: 780px)").matches) return;
  
    window.addEventListener("pointermove", (e) => {
      glow.style.left = `${e.clientX}px`;
      glow.style.top = `${e.clientY}px`;
    });
  }
  
  function initMagneticButtons() {
    document.querySelectorAll(".magnetic").forEach((el) => {
      el.addEventListener("pointermove", (e) => {
        const rect = el.getBoundingClientRect();
        const x = ((e.clientX - rect.left) / rect.width - 0.5) * 14;
        const y = ((e.clientY - rect.top) / rect.height - 0.5) * 14;
        el.style.transform = `translate(${x}px, ${y}px)`;
      });
  
      el.addEventListener("pointerleave", () => {
        el.style.transform = "translate(0,0)";
      });
    });
  }
  
  function initTiltCards() {
    document.querySelectorAll(".tilt-card").forEach((card) => {
      card.addEventListener("pointermove", (e) => {
        const rect = card.getBoundingClientRect();
        const px = (e.clientX - rect.left) / rect.width;
        const py = (e.clientY - rect.top) / rect.height;
        const rx = (0.5 - py) * 8;
        const ry = (px - 0.5) * 10;
        card.style.transform = `perspective(1200px) rotateX(${rx}deg) rotateY(${ry}deg) translateY(-4px)`;
      });
  
      card.addEventListener("pointerleave", () => {
        card.style.transform = "";
      });
    });
  }
  
  function initModal() {
    const modal = document.getElementById("leadModal");
    if (!modal) return;
  
    const close = () => modal.classList.remove("open");
  
    document.querySelectorAll("[data-open-modal]").forEach((btn) => {
      btn.addEventListener("click", () => modal.classList.add("open"));
    });
  
    document.querySelectorAll("[data-close-modal]").forEach((btn) => {
      btn.addEventListener("click", close);
    });
  
    modal.addEventListener("click", (e) => {
      if (e.target === modal) close();
    });
  
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") close();
    });
  }
  
  function initFaq() {
    document.querySelectorAll(".faq-item").forEach((item) => {
      const question = item.querySelector(".faq-question");
      if (!question) return;
  
      question.addEventListener("click", () => {
        item.classList.toggle("open");
      });
    });
  }
  
  function initLeadForms() {
    document.querySelectorAll(".lead-form").forEach((form) => {
      form.addEventListener("submit", async (e) => {
        e.preventDefault();

        const btn = form.querySelector('[type="submit"]');
        const note = form.querySelector(".success-note");

        const name    = form.querySelector('input[type="text"]')?.value?.trim() || "";
        const email   = form.querySelector('input[type="email"]')?.value?.trim() || "";
        const phone   = form.querySelector('input[type="tel"]')?.value?.trim() || "";
        const plan    = form.querySelector("select")?.value || "";
        const comment = form.querySelector("textarea")?.value?.trim() || "";
        const message = [plan, comment].filter(Boolean).join(". ") || "Заявка без коментаря";

        btn.disabled = true;
        btn.textContent = "Відправляємо…";

        try {
          const apiUrl = window.API_URL || "http://localhost:8000";
          const res = await fetch(`${apiUrl}/submit`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, email, phone, message, company: plan }),
          });

          if (res.ok) {
            if (note) {
              note.textContent = "✅ Заявку отримано! Ми зв'яжемось із вами найближчим часом.";
              note.classList.add("show");
            }
            form.reset();
          } else {
            const err = await res.json().catch(() => ({}));
            alert("Помилка: " + (err.detail || "Спробуйте ще раз"));
          }
        } catch (_) {
          alert("Не вдалось відправити. Перевірте, що сервер запущено.");
        } finally {
          btn.disabled = false;
          btn.textContent = "Відправити";
        }
      });
    });
  }
  
  function initFocusFilters() {
    const buttons = document.querySelectorAll(".filter-btn");
    if (!buttons.length) return;
  
    const note = document.getElementById("focusNote");
    const cells = document.querySelectorAll("[data-focuses]");
  
    const descriptions = {
      research: 'Підсвічуємо сценарії для довгих документів, аналітики та дослідницької роботи.',
      realtime: 'Підсвічуємо сценарії, де важливі швидкість реакції, тренди та більш живий потік.',
      office: 'Підсвічуємо сценарії офісної рутини, документів та everyday productivity.',
      budget: 'Підсвічуємо low-entry сценарії, де важливий мінімальний поріг входу.'
    };
  
    function activate(key) {
      buttons.forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.focus === key);
      });
  
      cells.forEach((cell) => {
        const raw = cell.dataset.focuses || "";
        const list = raw.split(",").map((x) => x.trim()).filter(Boolean);
        cell.classList.toggle("is-hot", list.includes(key));
      });
  
      if (note) note.textContent = descriptions[key] || "";
    }
  
    buttons.forEach((btn) => {
      btn.addEventListener("click", () => activate(btn.dataset.focus));
    });
  
    const current = document.querySelector(".filter-btn.active")?.dataset.focus || buttons[0].dataset.focus;
    activate(current);
  }
  
  function initRevealObserver() {
    const items = document.querySelectorAll(".reveal");
    if (!items.length) return;
  
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-ready");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.18 });
  
    items.forEach((item) => io.observe(item));
  }
  
  function initHomeScene() {
    const scene = document.querySelector(".morph-scene");
    if (!scene) return;
  
    gsap.set(".scene-copy.step-1", { autoAlpha: 1, y: 0 });
    gsap.set(".scene-copy.step-2, .scene-copy.step-3", { autoAlpha: 0, y: 30 });
    gsap.set(".compare-preview", { autoAlpha: 0, y: 40, scale: 0.92 });
  
    const tl = gsap.timeline({
      scrollTrigger: {
        trigger: scene,
        start: "top top",
        end: "bottom bottom",
        scrub: 1
      }
    });
  
    tl.to(".scene-copy.step-1", { autoAlpha: 0, y: -30, duration: 0.15 }, 0.15)
      .fromTo(".scene-copy.step-2", { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: 0.15 }, 0.22)
      .to(".spotlight-card", { scale: 0.82, y: -180, opacity: 0.72, duration: 0.35 }, 0.22)
      .to(".plan-fly.gemini", { x: -360, y: -120, rotate: -12, duration: 0.35 }, 0.28)
      .to(".plan-fly.grok", { x: 0, y: 200, rotate: 0, scale: 1.05, duration: 0.35 }, 0.28)
      .to(".plan-fly.copilot", { x: 360, y: -70, rotate: 12, duration: 0.35 }, 0.28)
      .to(".compare-preview", { autoAlpha: 1, y: 0, scale: 1, duration: 0.24 }, 0.42)
      .to(".scene-copy.step-2", { autoAlpha: 0, y: -30, duration: 0.12 }, 0.62)
      .fromTo(".scene-copy.step-3", { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: 0.12 }, 0.70);
  }
  
  function initHorizontalScroller() {
    const section = document.querySelector(".hscroll");
    const track = document.querySelector(".hscroll-track");
    const shell = document.querySelector(".hscroll-shell");
  
    if (!section || !track || !shell) return;
  
    const getX = () => Math.min(0, -(track.scrollWidth - shell.clientWidth));
  
    gsap.to(track, {
      x: getX,
      ease: "none",
      scrollTrigger: {
        trigger: section,
        start: "top top",
        end: "bottom bottom",
        scrub: 1
      }
    });
  
    window.addEventListener("resize", () => ScrollTrigger.refresh());
  }
  