const navToggle = document.getElementById("navToggle");
const navLinks = document.getElementById("navLinks");

if (navToggle) {
  navToggle.addEventListener("click", () => {
    navLinks.classList.toggle("show");
  });
}

function validateForm(formId) {
  const form = document.getElementById(formId);
  if (!form) return;

  form.addEventListener("submit", (event) => {
    const requiredFields = form.querySelectorAll("[required]");
    let valid = true;

    requiredFields.forEach((field) => {
      if (!field.value.trim()) {
        valid = false;
        field.style.borderColor = "#b00020";
      } else {
        field.style.borderColor = "#d6c6b7";
      }
    });

    if (!valid) {
      event.preventDefault();
      alert("Please fill in all required fields.");
    }
  });
}

validateForm("reservationForm");
validateForm("feedbackForm");
