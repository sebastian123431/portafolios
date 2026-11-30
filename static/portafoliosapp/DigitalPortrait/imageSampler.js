import { detectEdges } from "./edgeDetector.js";

export function samplePortrait(image, canvas, width) {
  const height = Math.max(1, Math.round(width * image.naturalHeight / image.naturalWidth));
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  if (!ctx) return null;

  canvas.width = width;
  canvas.height = height;
  ctx.drawImage(image, 0, 0, width, height);

  const imageData = ctx.getImageData(0, 0, width, height);
  const edges = detectEdges(imageData, width, height);
  return { imageData, edges, width, height };
}

export function readPixel(imageData, index) {
  const data = imageData.data;
  const offset = index * 4;
  return {
    r: data[offset],
    g: data[offset + 1],
    b: data[offset + 2],
    a: data[offset + 3] / 255,
  };
}
