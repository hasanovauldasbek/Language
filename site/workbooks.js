const query = document.querySelector('#query');
const group = document.querySelector('#group');
const count = document.querySelector('#book-count');
const empty = document.querySelector('#empty');
const books = Array.from(document.querySelectorAll('.books-table tbody tr'), (row) => ({
  row,
  label: row.textContent.toLocaleLowerCase('ru'),
}));

function applyFilters() {
  const terms = query.value.trim().toLocaleLowerCase('ru').split(/\s+/).filter(Boolean);
  let visible = 0;
  for (const { row, label } of books) {
    const matchesGroup = !group.value || group.value === row.dataset.group;
    row.hidden = !(matchesGroup && terms.every((term) => label.includes(term)));
    if (!row.hidden) visible += 1;
  }
  count.textContent = `${visible} из ${books.length}`;
  empty.hidden = visible !== 0;
}

query.addEventListener('input', applyFilters);
group.addEventListener('change', applyFilters);
applyFilters();
