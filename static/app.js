document.querySelectorAll('[data-example-code]').forEach((button) => {
  button.addEventListener('click', () => {
    const input = document.getElementById(button.dataset.searchTarget);
    if (!input) return;
    input.value = button.dataset.exampleCode;
    input.focus();
    input.dispatchEvent(new Event('input', { bubbles: true }));
    const status = button.parentElement.querySelector('.example-status');
    if (status) status.textContent = `Study code ${input.value} selected. Press Go to search.`;
  });
});
