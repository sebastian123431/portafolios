import { samplePortrait } from "./imageSampler.js?v=2";
import { generateGraph } from "./graphGenerator.js?v=2";
import { GraphRenderer } from "./graphRenderer.js?v=3";

const RECONSTRUCTION_MS = 5200;

function setPortraitMask(stage, progress) {
  const boundary = 8 + progress * 112;
  stage.style.setProperty("--portrait-progress", `${boundary.toFixed(2)}%`);
  stage.style.setProperty("--portrait-saturate", Math.max(0.42, 1 - progress * 0.52).toFixed(3));
  stage.style.setProperty("--portrait-contrast", (1 + progress * 0.1).toFixed(3));
  stage.style.setProperty("--frame-opacity", (0.18 + progress * 0.5).toFixed(3));
  const pulseOpacity = 0.18 + progress * 0.38;
  stage.parentElement?.style.setProperty("--pulse-opacity", pulseOpacity.toFixed(3));
  stage.parentElement?.style.setProperty("--pulse-opacity-soft", (pulseOpacity * 0.65).toFixed(3));
}

function normalizeProgress(progress) {
  return progress >= 0.965 ? 1 : Math.max(0, Math.min(1, progress));
}

function performanceProfile() {
  const memory = navigator.deviceMemory || 8;
  const cores = navigator.hardwareConcurrency || 8;
  const mobile = window.matchMedia("(max-width: 900px), (any-pointer: coarse)").matches;
  const reducedData = Boolean(navigator.connection?.saveData);
  const constrained = memory <= 4 || cores <= 4 || reducedData;

  return {
    sampleWidth: mobile ? 200 : 300,
    maxNodes: mobile ? (constrained ? 190 : 280) : constrained ? 320 : 520,
    fps: mobile || constrained ? 18 : 24,
    maxPixelRatio: mobile || constrained ? 1 : 1.5,
  };
}

function protectPortrait(root) {
  const protectedArea = root.querySelector("[data-protected-portrait]");
  if (!protectedArea) return;

  const blockImageAction = (event) => {
    event.preventDefault();
    event.stopPropagation();
  };

  protectedArea.querySelectorAll("img, canvas").forEach((element) => {
    element.draggable = false;
  });
  protectedArea.addEventListener("contextmenu", blockImageAction);
  protectedArea.addEventListener("dragstart", blockImageAction);
  protectedArea.addEventListener("selectstart", blockImageAction);
}

async function boot(root) {
  protectPortrait(root);
  const stage = root.querySelector(".portrait-stage");
  const image = root.querySelector(".portrait");
  const graphCanvas = root.querySelector(".graph");
  const analysisCanvas = root.querySelector(".analysis-canvas");
  const readout = root.querySelector(".progress-readout");
  const label = readout.querySelector("[data-progress-label]");

  if (!image.complete) {
    await new Promise((resolve) => {
      image.addEventListener("load", resolve, { once: true });
      image.addEventListener("error", resolve, { once: true });
    });
  }

  try {
    await image.decode();
  } catch {
    if (!image.naturalWidth) return;
  }

  if (!image.naturalWidth || !image.naturalHeight) return;

  stage.style.aspectRatio = `${image.naturalWidth} / ${image.naturalHeight}`;
  const profile = performanceProfile();
  const renderer = new GraphRenderer(graphCanvas, stage);
  if (!renderer.ctx) return;

  try {
    const sample = samplePortrait(image, analysisCanvas, profile.sampleWidth);
    if (!sample) return;
    const graph = generateGraph(sample, { maxNodes: profile.maxNodes });
    if (!graph.nodes.length) return;
    renderer.setGraph(graph);
  } catch {
    // Keep the original photo visible if canvas sampling fails.
    return;
  }

  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const canObserve = "IntersectionObserver" in window;
  const frameInterval = 1000 / profile.fps;
  let visible = !canObserve;
  let frameId = null;
  let lastFrameTime = null;
  let elapsed = 0;
  let needsResize = true;

  function scheduleFrame() {
    if (frameId === null && visible && !document.hidden) {
      frameId = requestAnimationFrame(renderFrame);
    }
  }

  function renderFrame(time) {
    frameId = null;
    const delta = lastFrameTime === null ? 0 : time - lastFrameTime;
    if (needsResize || lastFrameTime === null || delta >= frameInterval) {
      if (needsResize) {
        renderer.resize(profile.maxPixelRatio);
        needsResize = false;
      }
      if (!motion.matches) elapsed += delta;
      lastFrameTime = time;
      const progress = motion.matches
        ? 1
        : normalizeProgress((1 - Math.cos(Math.PI * elapsed / RECONSTRUCTION_MS)) / 2);
      setPortraitMask(stage, progress);
      const percentage = `${Math.round(progress * 100)}%`;
      if (label.textContent !== percentage) label.textContent = percentage;
      renderer.render(progress, elapsed);
      if (readout.hidden) readout.hidden = false;
    }
    if (!motion.matches) scheduleFrame();
  }

  function updateVisibility() {
    if (visible && !document.hidden) {
      scheduleFrame();
      return;
    }
    if (frameId !== null) cancelAnimationFrame(frameId);
    frameId = null;
    lastFrameTime = null;
  }

  window.addEventListener("resize", () => {
    needsResize = true;
    scheduleFrame();
  });
  motion.addEventListener?.("change", () => {
    lastFrameTime = null;
    scheduleFrame();
  });
  document.addEventListener("visibilitychange", updateVisibility);
  if (canObserve) {
    const observer = new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting && entry.intersectionRatio >= 0.05;
      updateVisibility();
    }, { threshold: 0.05 });
    observer.observe(stage);
  }
  scheduleFrame();
}

document.querySelectorAll("[data-digital-portrait]").forEach((root) => {
  boot(root);
});
