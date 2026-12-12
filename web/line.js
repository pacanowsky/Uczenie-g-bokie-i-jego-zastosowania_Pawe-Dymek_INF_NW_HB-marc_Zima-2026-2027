const $ = (id) => document.getElementById(id),
  ctx = $("scene").getContext("2d");
ctx.scale(2, 2);
const names = ["Dalsze pakowanie", "Do kontroli", "Odseparowane"],
  colors = ["#93deaa", "#ffcb6b", "#ff8978"];
const samples = [
  [3, 6, 9, 4, 5, 7, 10, 3],
  [9, 17, 69, 96, 98, 57, 20, 6],
  [4, 6, 24, 64, 76, 45, 11, 8],
  [6, 9, 4, 8, 7, 13, 5, 2],
  [4, 33, 81, 92, 87, 73, 25, 5],
  [2, 4, 10, 22, 12, 8, 9, 5],
];
const bars = [],
  counts = [];
for (let j = 0; j < 8; j++) {
  let d = document.createElement("div");
  d.className = "frame";
  d.innerHTML = '<div class="well"><div class="fill"></div></div><span></span>';
  $("bars").append(d);
  bars.push(d);
}
names.forEach((s, j) => {
  let d = document.createElement("div");
  d.className = "stat";
  d.innerHTML =
    '<span><i style="background:' +
    colors[j] +
    '"></i>' +
    s +
    "</span><output>0</output>";
  $("stats").append(d);
  counts.push(d.lastChild);
});
let measured = null;
let running = true,
  distance,
  items,
  id,
  scanned,
  totals,
  threshold;
function update() {
  threshold = +$("threshold").value;
  $("pct").textContent = threshold + "%";
  $("rule").textContent =
    "Odsuń przy co najmniej 2 ujęciach ≥ " +
    threshold +
    "%. Jeśli wszystkie są poniżej 30%, przepuść. Resztę skieruj do kontroli.";
}
$("threshold").oninput = () => {
  update();
  draw(0);
};
update();
// Numery torów odpowiadają kolejności liczników pod przenośnikiem.
function classify(scores) {
  const strong = scores.filter((score) => score >= threshold);
  if (strong.length >= 2) return 2;
  if (Math.max(...scores) < 30) return 0;
  return 1;
}
function add(x) {
  const scores = measured || samples[id % samples.length];
  items.push({
    id: ++id,
    x,
    scores,
    route: x >= 430 ? classify(scores) : null,
  });
}
function reset() {
  distance = 0;
  items = [];
  id = 0;
  totals = [0, 0, 0];
  if (measured) {
    add(0);
    scanned = items[0];
  } else {
    [855, 635, 415, 195, -25].forEach(add);
    scanned = items[2];
  }
  $("event").textContent = "Oczekiwanie na pierwsze jabłko…";
}
function startLine(scores) {
  measured = scores;
  if (!running) $("pause").click();
  $("mode").textContent = scores
    ? "Pomiar YOLO · 8 kadrów jednego jabłka"
    : "Symulacja na danych przykładowych";
  reset();
  draw(0);
}
$("demo").onclick = () => startLine(null);
$("reset").onclick = () => startLine(measured);
reset();
$("pause").onclick = () => {
  if (!running && measured && !items.length) reset();
  running = !running;
  $("pause").textContent = running ? "Ⅱ Pauza" : "▶ Wznów";
  $("live").textContent = running ? "● Linia w ruchu" : "Ⅱ Linia zatrzymana";
};
function box(x, y, w, h, r, c) {
  ctx.fillStyle = c;
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  ctx.fill();
}
function text(s, x, y, color = "#d2e6df", size = 14) {
  ctx.fillStyle = color;
  ctx.textAlign = "center";
  ctx.font = "600 " + size + "px system-ui";
  ctx.fillText(s, x, y);
}
function oval(x, y, rx, ry, c) {
  ctx.beginPath();
  ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
  ctx.fillStyle = c;
  ctx.fill();
}
function grad(x, y, x2, y2, cs) {
  let g = ctx.createLinearGradient(x, y, x2, y2);
  cs.forEach((c, i) => g.addColorStop(i / (cs.length - 1), c));
  return g;
}
function apple(fruit, y) {
  let x = fruit.x,
    angle = ((x - 210) / 220) * Math.PI * 2;
  ctx.save();
  ctx.translate(x, y);
  oval(3, 6, 34, 32, "#071b2380");
  let g = ctx.createRadialGradient(-13, -16, 1, 1, 1, 34);
  ["#ffb566", "#f35b36", "#bf2923", "#751e23"].forEach((c, i) =>
    g.addColorStop(i / 3, c),
  );
  oval(0, 0, 32, 31, g);
  for (let j = 0; j < 42; j++) {
    let a = j * 2.4 + angle,
      b = Math.sin(j * 23) * 0.9;
    if (Math.cos(a) > 0)
      oval(
        Math.sin(a) * 30 * Math.sqrt(1 - b * b),
        b * 29,
        0.85 * Math.cos(a),
        1,
        "#ffde8790",
      );
  }
  let q = angle - 2.95;
  if (!measured && Math.max(...fruit.scores) > 40 && Math.cos(q) > 0) {
    let u = Math.sin(q) * 26;
    oval(u, 3, 10 * Math.cos(q), 12, "#853b22");
    oval(u, 3, 7 * Math.cos(q), 9, "#452e19");
    oval(u - 1, 1, 4 * Math.cos(q), 5, "#69401d");
  }
  ctx.rotate(-0.35);
  oval(2, -24, 3, 7, "#6f3a18");
  oval(11, -27, 9, 4, "#a8c54f");
  ctx.restore();
  let col = fruit.route == null ? "#fafdfb" : colors[fruit.route];
  if (fruit.route !== null) {
    ctx.strokeStyle = col;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(x, y, 36, 0, Math.PI * 2);
    ctx.stroke();
  }
  box(x - 21, y + 37, 42, 19, 6, "#102d28");
  text("#" + fruit.id, x, y + 51, col, 12);
}
function draw(dt) {
  let dx = dt * 68;
  distance += dx;
  ctx.fillStyle = "#112f29";
  ctx.fillRect(0, 0, 1080, 325);
  for (let x = 10; x < 1080; x += 22)
    for (let y = 14; y < 325; y += 22) oval(x, y, 1, 1, "#21443c");
  box(0, 102, 1080, 124, 3, "#73958c");
  box(0, 109, 1080, 110, 0, "#243f3d");
  for (let x = 0; x < 1080; x += 24) {
    box(
      x,
      112,
      21,
      104,
      5,
      grad(x, 0, x + 21, 0, ["#48615f", "#94a7a3", "#667f7b", "#314d48"]),
    );
    box(x + 10 + 7 * Math.sin(distance / 11), 119, 2, 90, 1, "#bed2c999");
  }
  text("Podawanie", 92, 70);
  text("Obrót i skanowanie", 320, 57, "#c7ee9e", 16);
  box(210, 81, 220, 165, 10, "#8ffaac1f");
  ctx.strokeStyle = "#a0e9a1";
  ctx.lineWidth = 2;
  ctx.strokeRect(210, 84, 220, 156);
  for (let j = 0; j < 8; j++) box(217 + j * 26, 89, 22, 5, 2, "#b3ec93");
  text("8 ujęć / obrót", 320, 272, "#b7daca");
  text("Pakowanie →", 986, 71, colors[0], 16);
  let stroke = [0, 0, 0];
  for (let fruit of items) {
    if (fruit.p == null) fruit.x += dx;
    if (fruit.x >= 210 && fruit.x < 430) scanned = fruit;
    if (fruit.x >= 430 && fruit.route == null)
      fruit.route = classify(fruit.scores);
    let dest = fruit.route === 2 ? 620 : 825;
    if (fruit.route && fruit.x >= dest) {
      fruit.x = dest;
      fruit.p = (fruit.p || 0) + dx;
      stroke[fruit.route] =
        Math.max(0, Math.min(1, fruit.p / 48, (96 - fruit.p) / 48)) * 92;
    }
  }
  for (let [x, j] of [
    [620, 2],
    [825, 1],
  ]) {
    box(x - 49, 217, 98, 77, 8, "#26443f");
    box(x - 45, 217, 90, 69, 4, "#0c231f");
    text(names[j], x, 313, colors[j], 15);
    box(x - 10, 46, 20, 40 + stroke[j], 2, "#a0b7ad");
    box(x - 32, 17, 64, 47, 9, "#4e6965");
    box(x - 22, 25, 44, 10, 4, colors[j]);
    box(x - 40, 83 + stroke[j], 80, 14, 4, colors[j]);
  }
  for (let fruit of items) {
    let y =
      164 +
      Math.min(1, (fruit.p || 0) / 48) * 92 +
      Math.max(0, (fruit.p || 0) - 48) * 1.5;
    if (y < 288) apple(fruit, y);
    if (!fruit.done && (y >= 288 || fruit.x > 1115)) {
      fruit.done = true;
      totals[fruit.route]++;
      $("event").textContent =
        "Jabłko #" +
        fruit.id +
        " · " +
        names[fruit.route] +
        " · maks. " +
        Math.round(Math.max(...fruit.scores)) +
        "%";
    }
  }
  items = items.filter((fruit) => fruit.x <= 1115 && !(fruit.p >= 96));
  if (!measured && items.at(-1).x >= 0) add(items.at(-1).x - 220);
  if (measured && !items.length && running) {
    $("pause").click();
    $("live").textContent = "Zakończono pomiar";
    $("pause").textContent = "Odtwórz";
  }
  let visibleCount = Math.max(
    0,
    Math.min(8, Math.floor((scanned.x - 210) / 27.5) + 1),
  );
  $("fruit").textContent = "#" + scanned.id + " · " + visibleCount + "/8";
  bars.forEach((d, i) => {
    let v = scanned.scores[i],
      f = d.firstChild.firstChild;
    f.style.height = (i < visibleCount ? v : 0) + "%";
    f.style.background =
      v >= threshold ? "#df604d" : v >= 30 ? "#edae44" : "#439b77";
    d.lastChild.textContent = i < visibleCount ? Math.round(v) + "%" : "–";
  });
  counts.forEach((c, i) => (c.textContent = totals[i]));
  $("total").textContent = totals.reduce((a, b) => a + b, 0) + " szt.";
}
draw(0);
let last = performance.now();
function tick(now) {
  if (running && !$("belt").hidden)
    draw(Math.min(0.08, (now - last) / 1000) * +$("speed").value);
  last = now;
  requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
