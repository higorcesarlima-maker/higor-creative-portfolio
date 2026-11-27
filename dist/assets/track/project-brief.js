(() => {
  const form = document.querySelector('.brief-form');
  if (!form) return;

  const steps = [...form.querySelectorAll('fieldset')];
  const back = form.querySelector('[data-brief-back]');
  const next = form.querySelector('[data-brief-next]');
  const send = form.querySelector('[data-brief-send]');
  const progress = form.closest('section').querySelector('progress');
  const count = form.closest('section').querySelector('.brief-step-count');
  let step = 0;

  function show(index) {
    step = index;
    steps.forEach((group, position) => {
      group.hidden = group.disabled = position !== step;
    });
    back.hidden = step === 0;
    const last = step === steps.length - 1;
    next.hidden = last;
    send.hidden = !last;
    progress.value = step + 1;
    count.textContent = `0${step + 1} / 0${steps.length}`;
    steps[step].querySelector('legend').focus();
  }

  function prepareMessage() {
    const selected = name => form.querySelector(`input[name="${name}"]:checked + span`).textContent;
    const problem = form.elements.problem.value.trim();
    const pt = document.documentElement.lang === 'pt-BR';
    form.elements.text.value = pt
      ? `Oi, Higor! Gostaria de conversar sobre um projeto.\n\nProjeto: ${selected('project')}\nDesafio: ${problem}\nOrçamento: ${selected('budget')}`
      : `Hi, Higor! I’d like to discuss a project.\n\nProject: ${selected('project')}\nChallenge: ${problem}\nBudget: ${selected('budget')}`;
  }

  next.addEventListener('click', () => {
    if (step === 1) form.elements.problem.value = form.elements.problem.value.trim();
    if (!form.reportValidity()) return;
    if (step === steps.length - 2) prepareMessage();
    show(step + 1);
  });
  back.addEventListener('click', () => show(step - 1));
  form.addEventListener('submit', event => {
    if (step < steps.length - 1) {
      event.preventDefault();
      next.click();
      return;
    }
    event.preventDefault();
    const url = new URL(form.action);
    url.searchParams.set('text', form.elements.text.value.trim());
    window.location.assign(url);
  });
})();

