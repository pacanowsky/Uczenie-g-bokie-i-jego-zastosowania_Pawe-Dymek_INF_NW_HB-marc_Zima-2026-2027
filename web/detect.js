// Jedna klasa, surowe wyjście YOLO [1, 5, liczba propozycji].
const detector = (() => {
  let session;
  const assets = window.offline || {};
  function decode(text) {
    return Uint8Array.from(atob(text), (ch) => ch.charCodeAt(0));
  }
  async function load() {
    ort.env.wasm.numThreads = 1;
    if (assets.model) {
      const wasm = URL.createObjectURL(
        new Blob([decode(assets.wasm)], { type: "application/wasm" }),
      );
      ort.env.wasm.wasmPaths = {
        wasm,
        mjs: URL.createObjectURL(
          new Blob([decode(assets.loader)], { type: "text/javascript" }),
        ),
      };
    } else {
      ort.env.wasm.wasmPaths =
        "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/";
    }
    const model = assets.model ? decode(assets.model) : "web/apple.onnx";
    return ort.InferenceSession.create(model, { executionProviders: ["wasm"] });
  }

  function overlap(a, b) {
    const w = Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x));
    const h = Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
    return (w * h) / (a.w * a.h + b.w * b.h - w * h);
  }

  // Zostawiamy oryginalne proporcje. Szare pasy stanowią część wejścia sieci.
  function prepare(image, size) {
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = size;
    const context = canvas.getContext("2d");
    context.fillStyle = "#727272";
    context.fillRect(0, 0, size, size);
    const scale = size / Math.max(image.width, image.height);
    const w = Math.round(scale * image.width),
      h = Math.round(scale * image.height);
    const left = Math.floor((size - w) / 2),
      top = Math.floor((size - h) / 2);
    context.drawImage(image, left, top, w, h);
    const pixels = context.getImageData(0, 0, size, size).data;
    const area = size * size;
    const input = new Float32Array(3 * area);
    for (let i = 0; i < area; i++) {
      input[i] = pixels[i * 4] / 255;
      input[area + i] = pixels[i * 4 + 1] / 255;
      input[2 * area + i] = pixels[i * 4 + 2] / 255;
    }
    return {
      tensor: new ort.Tensor("float32", input, [1, 3, size, size]),
      left,
      top,
      w,
      h,
    };
  }

  function boxes(output, frame) {
    const data = output.data,
      n = output.dims[2],
      candidates = [];
    const bound = (x) => Math.max(0, Math.min(1, x));
    for (let j = 0; j < n; j++) {
      const score = data[4 * n + j];
      if (score < 0.05) continue;
      const cx = data[j] - frame.left,
        cy = data[n + j] - frame.top;
      const halfW = data[2 * n + j] / 2,
        halfH = data[3 * n + j] / 2;
      const x = bound((cx - halfW) / frame.w),
        y = bound((cy - halfH) / frame.h);
      const w = bound((cx + halfW) / frame.w) - x,
        h = bound((cy + halfH) / frame.h) - y;
      if (w > 0 && h > 0) candidates.push({ x, y, w, h, score });
    }
    candidates.sort((a, b) => b.score - a.score);
    const keep = [];
    for (const box of candidates) {
      if (!keep.some((other) => overlap(box, other) > 0.7)) keep.push(box);
      if (keep.length === 300) break;
    }
    return keep;
  }

  return async function detect(image) {
    try {
      session ??= load();
      const net = await session;
      const frame = prepare(image, net.inputMetadata[0].shape[2]);
      const outputs = await net.run({ [net.inputNames[0]]: frame.tensor });
      return boxes(outputs[net.outputNames[0]], frame);
    } catch (error) {
      session = null;
      console.error(error);
      throw new Error(
        "Nie udało się uruchomić detektora. Otwórz wersję offline lub uruchom stronę przez serwer HTTP.",
      );
    }
  };
})();
