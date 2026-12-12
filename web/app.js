const examples = [
  "23945062_20211025_223251_734.jpg",
  "23945062_20211027_153026_619.jpg",
  "23945062_20211104_131816_206.jpg",
  "23945062_20211025_204433_658.jpg",
  "23945062_20211104_140547_740.jpg",
  "23945062_20211104_143939_331.jpg",
];
let views = [],
  current = 0,
  showBoxes = true,
  busy = false;
const canvas = $("image"),
  photo = canvas.getContext("2d");
const percent = (value) => Math.round(value * 100) + "%";

function switchTab(id) {
  for (const button of document.querySelectorAll("nav button")) {
    const active = button.dataset.tab === id;
    button.setAttribute("aria-pressed", active);
    $(button.dataset.tab).hidden = !active;
  }
}
for (const btn of document.querySelectorAll("nav button")) {
  btn.onclick = () => switchTab(btn.dataset.tab);
}

function render() {
  $("cut").textContent = $("cutoff").value + "%";
  const frame = views[current];
  if (!frame) return;
  const { image, boxes } = frame;
  const visible = boxes.filter((b) => b.score >= +$("cutoff").value / 100);
  const width = canvas.width,
    height = canvas.height;
  const scale = Math.min(width / image.width, height / image.height);
  const w = image.width * scale,
    h = image.height * scale;
  const x = (width - w) / 2,
    y = (height - h) / 2;
  photo.clearRect(0, 0, width, height);
  photo.drawImage(image, x, y, w, h);
  if (showBoxes) {
    for (const b of visible) {
      const left = x + w * b.x,
        top = y + h * b.y;
      photo.strokeStyle = "#b9ff6c";
      photo.lineWidth = 4;
      photo.strokeRect(left, top, w * b.w, h * b.h);
      const tagX = Math.min(width - 66, left),
        tagY = top >= 32 ? top - 31 : top;
      photo.fillStyle = "#b9ff6c";
      photo.fillRect(tagX, tagY, 66, 31);
      photo.fillStyle = "#112e23";
      photo.font = "bold 22px system-ui";
      photo.fillText(percent(b.score), tagX + 5, tagY + 24);
    }
  }
  $("number").textContent = visible.length;
  $("peak").textContent = boxes.length ? percent(boxes[0].score) : "< 5%";
  $("status").textContent = visible.length
    ? "Model zaznaczył możliwe wady skórki. Sprawdź obszary w ramkach."
    : "Brak wykryć powyżej progu. Może być potrzebne inne ujęcie.";
  $("dot").style.background = visible.length ? "#ea9e47" : "#97b5aa";
  $("source").textContent = frame.name;
  for (const [i, button] of Array.from($("frames").children).entries()) {
    button.classList.toggle("active", i === current);
  }
}

function frameButtons() {
  $("frames").replaceChildren();
  if (views.length === 1) return;
  views.forEach(({ image, boxes }, index) => {
    const button = document.createElement("button"),
      thumb = new Image(),
      label = document.createElement("span");
    thumb.src = image.src;
    thumb.alt = "Kadr " + (index + 1);
    label.textContent = boxes.length ? percent(boxes[0].score) : "<5%";
    button.append(thumb, label);
    button.onclick = () => {
      current = index;
      render();
    };
    $("frames").append(button);
  });
}
async function loadPhoto(src) {
  const image = new Image();
  image.src = src;
  await image.decode();
  return image;
}

// Próbkowanie czasu zakłada jeden obrót w całym nagraniu i stałą prędkość.
async function readVideo(file) {
  const url = URL.createObjectURL(file),
    video = document.createElement("video");
  video.muted = true;
  const waitFor = (event) =>
    new Promise((resolve, reject) => {
      video["on" + event] = resolve;
      video.onerror = () =>
        reject(new Error("Nieobsługiwany film. Wybierz MP4 lub WebM."));
    });
  try {
    video.src = url;
    await waitFor("loadedmetadata");
    if (!isFinite(video.duration) || video.duration < 0.5)
      throw new Error("Film powinien trwać co najmniej pół sekundy.");
    const tmp = document.createElement("canvas");
    const scale = Math.min(
      1,
      1440 / Math.max(video.videoWidth, video.videoHeight),
    );
    tmp.width = video.videoWidth * scale;
    tmp.height = video.videoHeight * scale;
    const frames = [];
    for (let j = 0; j < 8; j++) {
      const seek = waitFor("seeked");
      video.currentTime = ((j + 0.5) * video.duration) / 8;
      await seek;
      tmp.getContext("2d").drawImage(video, 0, 0, tmp.width, tmp.height);
      frames.push(await loadPhoto(tmp.toDataURL("image/jpeg", 0.98)));
    }
    return frames;
  } finally {
    video.removeAttribute("src");
    video.load();
    URL.revokeObjectURL(url);
  }
}

async function analyze(files, example) {
  if (busy) return;
  busy = true;
  for (const control of document.querySelectorAll(
    "#inspect button,#inspect input",
  ))
    control.disabled = true;
  $("status").textContent = "Przygotowanie zdjęć…";
  $("showBoxes").setAttribute("aria-pressed", "true");
  const urls = [];
  views = [];
  current = 0;
  showBoxes = true;
  $("showBoxes").textContent = "Ukryj ramki";
  $("number").textContent = $("peak").textContent = "–";
  $("frames").replaceChildren();
  photo.clearRect(0, 0, canvas.width, canvas.height);
  for (const [i, b] of Array.from($("examples").children).entries())
    b.classList.toggle("active", examples[i] === example);
  try {
    let images;
    if (example) {
      images = [
        await loadPhoto(
          window.offline?.examples[example] || "web/samples/" + example,
        ),
      ];
    } else if (files.length === 1 && files[0].type.startsWith("video/")) {
      images = await readVideo(files[0]);
    } else {
      if (
        ![1, 8].includes(files.length) ||
        files.some((f) => !f.type.startsWith("image/"))
      )
        throw new Error(
          "Wybierz 1 zdjęcie, 8 zdjęć jednego jabłka albo 1 film.",
        );
      images = await Promise.all(
        files
          .sort((a, b) => a.name.localeCompare(b.name, "pl", { numeric: true }))
          .map((file) => {
            const url = URL.createObjectURL(file);
            urls.push(url);
            return loadPhoto(url);
          }),
      );
    }
    for (let i = 0; i < images.length; i++) {
      const image = images[i];
      const name = example
        ? "SSDA · Przykład " + (examples.indexOf(example) + 1)
        : "Kadr " + (i + 1) + " / " + images.length;
      $("status").textContent = "Analiza · " + (i + 1) + " z " + images.length;
      const boxes = await detector(image);
      views.push({ image, boxes, name });
    }
    frameButtons();
    render();
  } catch (error) {
    views = [];
    $("source").textContent = "Brak wyniku";
    $("status").textContent =
      error instanceof Error ? error.message : "Nie udało się odczytać pliku.";
  } finally {
    urls.forEach((url) => URL.revokeObjectURL(url));
    busy = false;
    for (const control of document.querySelectorAll(
      "#inspect button,#inspect input",
    ))
      control.disabled = false;
    $("save").disabled = !views.length;
    $("send").disabled = views.length !== 8;
  }
}

$("files").onchange = (event) => {
  const files = Array.from(event.target.files);
  event.target.value = "";
  if (files.length) analyze(files);
};
$("showBoxes").onclick = () => {
  showBoxes = !showBoxes;
  $("showBoxes").textContent = showBoxes ? "Ukryj ramki" : "Pokaż ramki";
  $("showBoxes").setAttribute("aria-pressed", showBoxes);
  render();
};
$("cutoff").value = report.cutoff;
$("cutoff").oninput = render;
$("send").onclick = () => {
  const scores = views.map((view) => (view.boxes[0]?.score || 0) * 100);
  startLine(scores);
  switchTab("belt");
};
$("save").onclick = () => {
  const rows = ["kadr,prog,wynik,x_lewy,y_gorny,szerokosc,wysokosc"];
  views.forEach(({ boxes }, i) => {
    const threshold = +$("cutoff").value / 100;
    const chosen = boxes.filter((b) => b.score >= threshold);
    if (!chosen.length)
      rows.push([i + 1, threshold, "", "", "", "", ""].join(","));
    for (const b of chosen)
      rows.push([i + 1, threshold, b.score, b.x, b.y, b.w, b.h].join(","));
  });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(
    new Blob([rows.join("\r\n")], { type: "text/csv" }),
  );
  link.download = "freshcheck.csv";
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
examples.forEach((name, index) => {
  const button = document.createElement("button"),
    img = new Image();
  img.alt = "Przykład " + (index + 1);
  img.src = window.offline?.examples[name] || "web/samples/" + name;
  button.append(img);
  button.onclick = () => analyze([], name);
  $("examples").append(button);
});
$("subtitle").textContent =
  "YOLO11n · " +
  report.size +
  " px · SSDA · 495 zdjęć treningowych, 110 walidacyjnych i 105 testowych.";
$("testText").textContent = report.test;
for (const item of report.rows) {
  const row = $("results").insertRow();
  if (item.selected) row.className = "selected";
  for (const cell of item.values) row.insertCell().textContent = cell;
}
render();
if (location.protocol === "file:" && !window.offline) {
  $("status").textContent =
    "Uruchom serwer zgodnie z README lub otwórz plik output/FreshCheck.html po zbudowaniu wersji offline.";
} else {
  analyze([], examples[0]);
}
