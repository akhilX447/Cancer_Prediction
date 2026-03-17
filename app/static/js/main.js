const revealTargets = document.querySelectorAll(
  ".hero-text, .hero-card, .feature, .panel, .auth-card, .callout"
);

revealTargets.forEach((element, index) => {
  element.classList.add("reveal");
  element.style.transitionDelay = `${index * 60}ms`;
});

window.addEventListener("load", () => {
  document.body.classList.add("loaded");
});
