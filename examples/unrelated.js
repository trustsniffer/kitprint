// An ordinary image slider: different code, different structure.
var slides = document.querySelectorAll(".slide");
var current = 0;
function show(index) {
  for (var i = 0; i < slides.length; i++) { slides[i].style.display = i === index ? "block" : "none"; }
  current = index;
}
function next() { show((current + 1) % slides.length); }
function previous() { show((current - 1 + slides.length) % slides.length); }
document.getElementById("next").addEventListener("click", next);
document.getElementById("prev").addEventListener("click", previous);
setInterval(next, 5000);
show(0);
var dots = document.querySelectorAll(".dot");
for (var d = 0; d < dots.length; d++) { dots[d].addEventListener("click", function (e) { show(Number(e.target.getAttribute("data-i"))); }); }
