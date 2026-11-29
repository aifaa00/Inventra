// Auto-hide flash messages after 4 seconds
document.querySelectorAll('.flash').forEach(msg => {
  setTimeout(() => { msg.style.transition = '0.5s'; msg.style.opacity = '0'; }, 4000);
  setTimeout(() => msg.remove(), 4600);
});

// Live search on tables (filters rows as you type)
const search = document.getElementById('search');
if (search) {
  search.addEventListener('input', () => {
    const term = search.value.toLowerCase();
    document.querySelectorAll('tbody tr, table tr:not(:first-child)').forEach(row => {
      row.style.display = row.innerText.toLowerCase().includes(term) ? '' : 'none';
    });
  });
}

// Password strength / confirm check on register form
const regForm = document.querySelector('form[action*="register"], #registerForm');
if (regForm) {
  regForm.addEventListener('submit', e => {
    const pw = regForm.querySelector('input[name="password"]').value;
    if (pw.length < 6) { e.preventDefault(); alert('Password must be at least 6 characters.'); }
  });
}