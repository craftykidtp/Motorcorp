(() => {
  "use strict";
  const stage = document.getElementById("explodedStage");
  const list = document.getElementById("componentList");
  if (!stage || !list) return;
  const svg = document.getElementById("bikeBlueprint");
  const slider = document.getElementById("explodeRange");
  const output = document.getElementById("explodeValue");
  const nameOut = document.getElementById("stageCalloutName");
  const detailTitle = document.getElementById("detailTitle");
  const detailSystem = document.getElementById("detailSystem");
  const detailDescription = document.getElementById("detailDescription");
  const detailNumber = document.getElementById("detailNumber");
  const rows = [...list.querySelectorAll(".component-row")];
  const vectors = {
    frame: [0, 0], engine: [0, 75], tank: [0, -82], "front-fork": [-78, -44],
    "front-wheel": [-145, 26], "rear-wheel": [145, 26], brakes: [0, -122],
    swingarm: [106, 74], "rear-shock": [80, -58], exhaust: [68, 118],
    drivetrain: [108, 18], controls: [-115, -112], bodywork: [18, -145]
  };
  let selected = rows[0] || null;
  let labelsVisible = true;

  function setExplode(value) {
    const amount = Math.max(0, Math.min(100, Number(value) || 0)) / 100;
    if (slider) slider.value = String(Math.round(amount * 100));
    if (output) output.value = `${Math.round(amount * 100)}%`;
    svg.querySelectorAll(".assembly-part").forEach((part) => {
      const slug = part.dataset.component;
      const [dx, dy] = vectors[slug] || [0, 0];
      const factor = amount * 0.78;
      part.setAttribute("transform", `translate(${(dx * factor).toFixed(1)} ${(dy * factor).toFixed(1)})`);
    });
    stage.classList.toggle("is-exploded", amount > 0.04);
  }
  function selectComponent(row) {
    if (!row) return;
    selected = row;
    rows.forEach((item) => item.classList.toggle("is-active", item === row));
    const slug = row.dataset.component;
    svg.querySelectorAll(".assembly-part").forEach((part) => part.classList.toggle("is-selected", part.dataset.component === slug));
    const name = row.dataset.name || "Component";
    if (nameOut) nameOut.textContent = name;
    if (detailTitle) detailTitle.textContent = name;
    if (detailSystem) detailSystem.textContent = (row.dataset.system || "MOTORCYCLE SYSTEM").toUpperCase();
    if (detailDescription) detailDescription.textContent = row.dataset.description || "Refer to the motorcycle-specific service documentation.";
    if (detailNumber) detailNumber.textContent = `${String(rows.indexOf(row) + 1).padStart(2, "0")} — ${rows.length}`;
  }
  rows.forEach((row) => row.addEventListener("click", () => selectComponent(row)));
  svg.querySelectorAll(".assembly-part").forEach((part) => {
    part.setAttribute("tabindex", "0");
    part.setAttribute("role", "button");
    part.addEventListener("click", () => {
      const target = rows.find((row) => row.dataset.component === part.dataset.component);
      selectComponent(target);
    });
    part.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        const target = rows.find((row) => row.dataset.component === part.dataset.component);
        selectComponent(target);
      }
    });
  });
  slider?.addEventListener("input", () => setExplode(slider.value));
  document.getElementById("reassembleView")?.addEventListener("click", () => setExplode(0));
  document.getElementById("explodeView")?.addEventListener("click", () => setExplode(100));
  document.getElementById("toggleLabels")?.addEventListener("click", (event) => {
    labelsVisible = !labelsVisible;
    svg.classList.toggle("labels-hidden", !labelsVisible);
    event.currentTarget.classList.toggle("active", labelsVisible);
  });
  if (selected) selectComponent(selected);
  setExplode(0);
})();
