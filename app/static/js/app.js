document.querySelectorAll(".tabs").forEach((tabs) => {
  const buttons = tabs.querySelectorAll(".tab");
  buttons.forEach((button) => {
    button.addEventListener("click", () => {
      const target = document.getElementById(button.dataset.tab);
      if (!target) return;
      buttons.forEach((item) => item.classList.remove("active"));
      tabs.parentElement.querySelectorAll(".tab-content").forEach((panel) => panel.classList.remove("active"));
      button.classList.add("active");
      target.classList.add("active");
    });
  });
});

document.querySelectorAll(".payment-form").forEach((form) => {
  form.addEventListener("submit", () => {
    const button = form.querySelector("button[type='submit']");
    if (button) {
      button.disabled = true;
      button.textContent = "Processando...";
    }
  });
});
