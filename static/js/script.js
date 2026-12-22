/**
 * Unique Fabricators — Smart Company Portal Interactive Scripts
 */
document.addEventListener("DOMContentLoaded", () => {
  // 1. Show / Hide Password toggles
  document.querySelectorAll(".toggle-password").forEach((btn) => {
    btn.addEventListener("click", () => {
      const targetId = btn.getAttribute("data-target");
      const input = document.getElementById(targetId);
      if (!input) return;

      const showing = input.type === "text";
      input.type = showing ? "password" : "text";
      btn.classList.toggle("is-visible", !showing);
      btn.setAttribute("aria-label", showing ? "Show password" : "Hide password");
    });
  });

  // 2. Toast notifications auto-dismiss + close buttons
  document.querySelectorAll("[data-toast]").forEach((toast) => {
    const closeToast = () => {
      toast.classList.add("is-leaving");
      window.setTimeout(() => toast.remove(), 260);
    };

    const closeBtn = toast.querySelector("[data-toast-close]");
    if (closeBtn) {
      closeBtn.addEventListener("click", closeToast);
    }
    window.setTimeout(closeToast, 5500);
  });

  // 3. Mobile sidebar drawer
  const sidebar = document.getElementById("sidebar");
  const sidebarBackdrop = document.getElementById("sidebarBackdrop");
  const menuToggle = document.getElementById("menuToggle");
  const sidebarClose = document.getElementById("sidebarClose");

  const setSidebarOpen = (open) => {
    if (!sidebar || !sidebarBackdrop) return;
    sidebar.classList.toggle("is-open", open);
    sidebarBackdrop.classList.toggle("is-open", open);
    document.body.style.overflow = open ? "hidden" : "";
  };

  if (menuToggle) {
    menuToggle.addEventListener("click", () => setSidebarOpen(true));
  }
  if (sidebarClose) {
    sidebarClose.addEventListener("click", () => setSidebarOpen(false));
  }
  if (sidebarBackdrop) {
    sidebarBackdrop.addEventListener("click", () => setSidebarOpen(false));
  }
  document.querySelectorAll("[data-section-link]").forEach((link) => {
    link.addEventListener("click", () => setSidebarOpen(false));
  });

  // 4. Client-side validation helpers
  const emailRegex = /^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$/;
  const nameRegex = /^[A-Za-z][A-Za-z\s.'\-]{1,99}$/;

  const setFieldError = (inputId, errorId, message) => {
    const input = document.getElementById(inputId);
    const errorEl = document.getElementById(errorId);
    if (errorEl) errorEl.textContent = message;
    if (input) {
      const wrapper = input.closest(".input-wrapper");
      if (wrapper) wrapper.classList.toggle("has-error", Boolean(message));
    }
  };

  // Login form validation
  const loginForm = document.getElementById("loginForm");
  if (loginForm) {
    loginForm.addEventListener("submit", (event) => {
      let valid = true;
      const email = (document.getElementById("email")?.value || "").trim();
      const password = document.getElementById("password")?.value || "";

      if (!email) {
        setFieldError("email", "emailError", "Please enter your email address.");
        valid = false;
      } else if (!emailRegex.test(email)) {
        setFieldError("email", "emailError", "Please enter a valid email address.");
        valid = false;
      } else {
        setFieldError("email", "emailError", "");
      }

      if (!password) {
        setFieldError("password", "passwordError", "Please enter your password.");
        valid = false;
      } else {
        setFieldError("password", "passwordError", "");
      }

      if (!valid) {
        event.preventDefault();
      }
    });
  }

  // Registration form validation + password strength indicator
  const registerForm = document.getElementById("registerForm");
  const regPassword = document.getElementById("reg_password");
  const strengthBar = document.getElementById("strengthBar");
  const strengthHint = document.getElementById("strengthHint");

  if (regPassword && strengthBar && strengthHint) {
    regPassword.addEventListener("input", () => {
      const value = regPassword.value;
      let score = 0;
      if (value.length >= 8) score += 1;
      if (/[A-Za-z]/.test(value) && /\d/.test(value)) score += 1;
      if (/[A-Z]/.test(value) && /[a-z]/.test(value)) score += 1;
      if (/[^A-Za-z0-9]/.test(value) || value.length >= 12) score += 1;

      const levels = [
        { width: "0%", color: "transparent", text: "Use at least 8 characters with letters and numbers." },
        { width: "25%", color: "#D94848", text: "Weak password — add more length, letters, and numbers." },
        { width: "50%", color: "#E09100", text: "Fair password — adding uppercase or symbols makes it stronger." },
        { width: "75%", color: "#087BC1", text: "Good password strength." },
        { width: "100%", color: "#169B5C", text: "Strong password." },
      ];
      const level = value.length === 0 ? levels[0] : levels[Math.min(score, 4)];
      strengthBar.style.width = level.width;
      strengthBar.style.background = level.color;
      strengthHint.textContent = level.text;
    });
  }

  if (registerForm) {
    registerForm.addEventListener("submit", (event) => {
      let valid = true;
      const fullName = (document.getElementById("full_name")?.value || "").trim().replace(/\s+/g, " ");
      const email = (document.getElementById("reg_email")?.value || "").trim();
      const password = regPassword?.value || "";
      const confirmPassword = document.getElementById("confirm_password")?.value || "";

      if (!fullName) {
        setFieldError("full_name", "fullNameError", "Full name is required.");
        valid = false;
      } else if (!nameRegex.test(fullName)) {
        setFieldError("full_name", "fullNameError", "Enter a valid name (2–100 letters).");
        valid = false;
      } else {
        setFieldError("full_name", "fullNameError", "");
      }

      if (!email) {
        setFieldError("reg_email", "regEmailError", "Email address is required.");
        valid = false;
      } else if (!emailRegex.test(email)) {
        setFieldError("reg_email", "regEmailError", "Please enter a valid email address.");
        valid = false;
      } else {
        setFieldError("reg_email", "regEmailError", "");
      }

      if (password.length < 8) {
        setFieldError("reg_password", "regPasswordError", "Password must be at least 8 characters.");
        valid = false;
      } else if (!/[A-Za-z]/.test(password) || !/\d/.test(password)) {
        setFieldError("reg_password", "regPasswordError", "Include at least one letter and one number.");
        valid = false;
      } else {
        setFieldError("reg_password", "regPasswordError", "");
      }

      if (!confirmPassword) {
        setFieldError("confirm_password", "confirmPasswordError", "Please confirm your password.");
        valid = false;
      } else if (password !== confirmPassword) {
        setFieldError("confirm_password", "confirmPasswordError", "Passwords do not match.");
        valid = false;
      } else {
        setFieldError("confirm_password", "confirmPasswordError", "");
      }

      if (!valid) {
        event.preventDefault();
      }
    });
  }
});
