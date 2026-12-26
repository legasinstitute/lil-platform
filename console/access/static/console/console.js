// Ask before a form with data-confirm is sent. In a file because the Console's security policy blocks inline code.
document.addEventListener('submit', function (e) {
  var q = e.target.getAttribute('data-confirm');
  if (q && !window.confirm(q)) { e.preventDefault(); }
});
