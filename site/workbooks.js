const query = document.querySelector('#query');
const group = document.querySelector('#group');
const count = document.querySelector('#book-count');
const empty = document.querySelector('#empty');
const tokens = text => text.toLocaleLowerCase('ru').replaceAll('ё', 'е').match(/[\p{L}\p{N}]+/gu) || [];
const searchTerms = text => tokens(text).map(term => /^\d+$/.test(term) ? String(Number(term)) : term);
const books = Array.from(document.querySelectorAll('.books-table tbody tr'), (row) => ({
  row,
  label: searchTerms(`${row.textContent} ${row.dataset.search || ''}`),
}));

function applyFilters() {
  const terms = searchTerms(query.value).filter(term => !['к', 'для', 'по'].includes(term));
  let visible = 0;
  for (const { row, label } of books) {
    const matchesGroup = !group.value || group.value === row.dataset.group;
    const matchesTerms = terms.every(term => /^\d+$/.test(term)
      ? label.includes(term) : label.some(word => word.includes(term)));
    row.hidden = !(matchesGroup && matchesTerms);
    if (!row.hidden) visible += 1;
  }
  count.textContent = `${visible} из ${books.length}`;
  empty.hidden = visible !== 0;
}

query.addEventListener('input', applyFilters);
group.addEventListener('change', applyFilters);
applyFilters();
