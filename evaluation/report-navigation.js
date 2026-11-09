const navigationLinks = document.querySelectorAll('nav a');
const sectionObserver = new IntersectionObserver(entries => {
  for (const entry of entries) {
    if (entry.isIntersecting) {
      navigationLinks.forEach(link => {
        link.classList.toggle('active', link.hash === '#' + entry.target.id);
      });
    }
  }
}, { rootMargin: '-10% 0px -65% 0px' });

document.querySelectorAll('section[id]').forEach(section => sectionObserver.observe(section));
