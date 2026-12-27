/* Dark Souls Trilogie Guide — Application Web PWA autonome (file:// compatible)
 * Aucune donnée inventée, aucune image protégée hébergée, 0 télémétrie, 0 serveur requis. */
(() => {
  "use strict";

  const DATA = window.DS_GUIDE_DATA;
  const STATE_KEY = "ds_guide_web_state_v1";
  const BACKUP_KEY = "ds_guide_web_backup_v1";
  const DB_NAME = "ds_guide_images_v1";
  const DB_STORE = "images";
  const MAX_UNDO = 30;

  const DEFAULT_STATE = () => ({
    schema_version: 1,
    game: "ds1",
    tab: "guide",
    more_subtab: "forecast",
    console: "PS5",
    has_ps_plus: false,
    has_coop_help: false,
    auto_unmask: true,
    preferred_styles: ["melee", "shield"],
    cycle: 1,
    zone_by_game: { ds1: "zone_01", ds2: "ds2_zone_01", ds3: "ds3_zone_01" },
    floor_idx: 0,
    map_text_mode: false,
    map_show_locked: false,
    map_filters: { fire: true, item: true, npc: true, danger: true },
    filter_missable: false,
    filter_remaining: false,
    trophy_missable: false,
    lore_detail: false,
    online_meta: false,
    hours_played: 0,
    build_input: {
      level: 10, vit: 12, att: 10, end: 12, str_stat: 12, dex: 12, res: 10, int_stat: 10, fai: 10,
      weapon: ""
    },
    visited_zones: [],
    checked_items: [],
    obtained_trophies: [],
    seen_lore_ids: [],
    ng_checklist: []
  });

  // État persistant (localStorage) + état temporaire anti-spoil (mémoire de session)
  let state = loadState();
  let undoStack = [];
  let itemLevels = new Map();
  let revealedTrophies = new Set();
  let revealedSources = new Set();
  let revealedZones = new Set();
  let revealedImages = new Set();
  let revealedBossSouls = new Set();
  let revealedBuildGear = false;
  let localImagesCache = new Map(); // id -> dataURL (chargé depuis IndexedDB)
  let pendingImageTargetId = null;
  let pendingSourceUrl = "";
  let pendingImportState = null;
  let mapZoom = 1, mapPanX = 0, mapPanY = 0;
  let toastTimer = null;

  // Helpers DOM & sécurité XSS
  const $ = (sel) => document.querySelector(sel);
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[c]));

  function safeSet(arr, id, on) {
    const set = new Set(arr || []);
    if (on) set.add(id); else set.delete(id);
    return Array.from(set);
  }
  function has(arr, id) { return Array.isArray(arr) && arr.includes(id); }

  function loadState() {
    try {
      const raw = localStorage.getItem(STATE_KEY);
      if (!raw) return DEFAULT_STATE();
      const parsed = JSON.parse(raw);
      return {
        ...DEFAULT_STATE(),
        ...parsed,
        zone_by_game: { ...DEFAULT_STATE().zone_by_game, ...(parsed.zone_by_game || {}) },
        map_filters: { ...DEFAULT_STATE().map_filters, ...(parsed.map_filters || {}) },
        build_input: { ...DEFAULT_STATE().build_input, ...(parsed.build_input || {}) }
      };
    } catch (_) {
      return DEFAULT_STATE();
    }
  }

  function saveState() {
    try {
      localStorage.setItem(STATE_KEY, JSON.stringify(state));
    } catch (_) {
      showToast("Stockage local plein ou bloqué — pense à exporter ta sauvegarde JSON.");
    }
  }

  function pushUndo() {
    undoStack.push(JSON.stringify(state));
    if (undoStack.length > MAX_UNDO) undoStack.shift();
    updateUndoBtn();
  }

  function undo() {
    if (!undoStack.length) return;
    state = JSON.parse(undoStack.pop());
    saveState();
    updateUndoBtn();
    showToast("Dernière action annulée.");
    render();
  }

  function updateUndoBtn() {
    const btn = $("#btn-undo");
    if (btn) btn.disabled = undoStack.length === 0;
  }

  function showToast(msg) {
    const el = $("#status-toast");
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.hidden = true; }, 3500);
  }

  // IndexedDB pour les captures d'écran & cartes locales de l'utilisateur
  function openImageDb() {
    return new Promise((resolve, reject) => {
      if (!("indexedDB" in window)) return reject(new Error("IndexedDB indisponible"));
      const req = indexedDB.open(DB_NAME, 1);
      req.onupgradeneeded = () => {
        if (!req.result.objectStoreNames.contains(DB_STORE)) {
          req.result.createObjectStore(DB_STORE);
        }
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
  }

  async function loadAllLocalImages() {
    try {
      const db = await openImageDb();
      await new Promise((resolve) => {
        const tx = db.transaction(DB_STORE, "readonly");
        const store = tx.objectStore(DB_STORE);
        const keysReq = store.getAllKeys();
        const valsReq = store.getAll();
        tx.oncomplete = () => {
          const keys = keysReq.result || [];
          const vals = valsReq.result || [];
          keys.forEach((k, i) => localImagesCache.set(String(k), vals[i]));
          resolve();
        };
        tx.onerror = () => resolve();
      });
    } catch (_) {
      // Silencieux si bloqué en navigation privée stricte
    }
  }

  async function saveLocalImage(id, dataUrl) {
    localImagesCache.set(id, dataUrl);
    try {
      const db = await openImageDb();
      await new Promise((resolve, reject) => {
        const tx = db.transaction(DB_STORE, "readwrite");
        tx.objectStore(DB_STORE).put(dataUrl, id);
        tx.oncomplete = resolve;
        tx.onerror = () => reject(tx.error);
      });
    } catch (_) {
      showToast("Image gardée pour cette session (stockage local IndexedDB refusé).");
    }
  }

  async function deleteLocalImage(id) {
    localImagesCache.delete(id);
    revealedImages.delete(id);
    try {
      const db = await openImageDb();
      await new Promise((resolve) => {
        const tx = db.transaction(DB_STORE, "readwrite");
        tx.objectStore(DB_STORE).delete(id);
        tx.oncomplete = resolve;
      });
    } catch (_) {}
  }

  function compressImageFile(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onerror = () => reject(new Error("Lecture image impossible"));
      reader.onload = () => {
        const img = new Image();
        img.onerror = () => reject(new Error("Format d'image non reconnu"));
        img.onload = () => {
          const maxSide = 1280;
          let { width, height } = img;
          if (width > maxSide || height > maxSide) {
            const ratio = Math.min(maxSide / width, maxSide / height);
            width = Math.round(width * ratio);
            height = Math.round(height * ratio);
          }
          const canvas = document.createElement("canvas");
          canvas.width = width;
          canvas.height = height;
          canvas.getContext("2d").drawImage(img, 0, 0, width, height);
          try {
            resolve(canvas.toDataURL("image/webp", 0.78));
          } catch (_) {
            resolve(canvas.toDataURL("image/jpeg", 0.78));
          }
        };
        img.src = reader.result;
      };
      reader.readAsDataURL(file);
    });
  }

  // Helpers jeu & progression
  const gameData = () => DATA.games[state.game] || DATA.games.ds1;
  const activeZoneId = () => state.zone_by_game[state.game] || gameData().zones[0].id;
  const activeZone = () => gameData().zones.find((z) => z.id === activeZoneId()) || gameData().zones[0];

  function zoneDisplayName(z) {
    const unlocked = revealedZones.has(z.id) || (state.auto_unmask && has(state.visited_zones, z.id));
    return unlocked ? `${z.safe_label} — ${z.real_name}` : z.safe_label;
  }

  function itemLevel(item) {
    if (itemLevels.has(item.id)) return itemLevels.get(item.id);
    if (state.auto_unmask) {
      if (has(state.checked_items, item.id)) return 2;
      if (item.related_trophy_id && has(state.obtained_trophies, item.related_trophy_id)) return 2;
    }
    return 0;
  }

  const LEVEL_NAMES = ["Masqué", "Indice", "Précis", "Complet"];

  function computeForecast(g) {
    const nonPlat = g.trophies.filter((t) => t.grade !== "platine");
    const done = nonPlat.filter((t) => has(state.obtained_trophies, t.id)).length;
    const total = nonPlat.length;
    const pct = total ? (done / total) * 100 : 0;
    const remRatio = Math.max(0, 1 - done / Math.max(1, total));
    const onlineFactor = state.has_ps_plus && state.has_coop_help ? 0.85 : (state.has_ps_plus ? 0.93 : 1.0);
    const minH = done >= total ? 0 : Math.round(g.planning.base_estimate_hours_min * remRatio * onlineFactor * 10) / 10;
    const maxH = done >= total ? 0 : Math.round(g.planning.base_estimate_hours_max * remRatio * onlineFactor * 10) / 10;
    const modeLabel = state.has_ps_plus && state.has_coop_help
      ? "PS Plus + aide en ligne (−15 % estimé sur farm/boss)"
      : state.has_ps_plus
        ? "PS Plus solo (−7 % estimé, cloud dispo)"
        : "Hors ligne / solo (100 % faisable sans PS Plus, sauvegardes USB)";
    return { done, total, pct, minH, maxH, onlineFactor, modeLabel };
  }

  function hideAll() {
    itemLevels.clear();
    revealedTrophies.clear();
    revealedSources.clear();
    revealedZones.clear();
    revealedImages.clear();
    revealedBossSouls.clear();
    revealedBuildGear = false;
    showToast("Tout a été remasqué et reflouté.");
    render();
  }

  // Fallback dialog closedby="any" (Safari) conformément à modern-web-guidance
  function installClosedByFallback() {
    if ("closedBy" in HTMLDialogElement.prototype) return;
    const outside = (e, d) => {
      const r = d.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    document.querySelectorAll('dialog[closedby="any"]').forEach((dlg) => {
      let pressed = false;
      dlg.addEventListener("pointerdown", (e) => { pressed = outside(e, dlg); });
      dlg.addEventListener("pointerup", (e) => { if (pressed && outside(e, dlg)) dlg.close(); });
    });
  }

  function openSourceWarning(url, label) {
    if (!url || !url.startsWith("https://")) {
      showToast("Lien externe refusé (seul HTTPS est autorisé).");
      return;
    }
    pendingSourceUrl = url;
    $("#dlg-source-meta").textContent = `${label ? label + " — " : ""}${url}`;
    $("#dlg-source").showModal();
  }

  function openLightbox(id, altText) {
    const src = localImagesCache.get(id);
    if (!src) return;
    const img = $("#dlg-lightbox-img");
    img.src = src;
    img.alt = altText || "Capture ajoutée par l'utilisateur";
    $("#dlg-lightbox-title").textContent = altText || "Image en plein écran";
    $("#dlg-lightbox").showModal();
  }

  function renderImageSlot(slotId, altSafe, wikiUrl, title = "Image / capture locale") {
    const dataUrl = localImagesCache.get(slotId);
    const rev = revealedImages.has(slotId);
    if (dataUrl) {
      return `
        <div class="img-slot">
          <div class="spoiler-img-wrap">
            <img src="${dataUrl}" alt="${esc(altSafe)}" class="spoiler-img ${rev ? "" : "is-blurred"}"
                 data-action="${rev ? "lightbox" : "toggle-img"}" data-id="${esc(slotId)}" data-alt="${esc(altSafe)}" loading="lazy">
            ${rev ? "" : `<button type="button" class="spoiler-overlay-btn" data-action="toggle-img" data-id="${esc(slotId)}">◎ Toucher pour révéler l'image</button>`}
          </div>
          <div class="row">
            <button type="button" class="btn btn-sm" data-action="toggle-img" data-id="${esc(slotId)}">${rev ? "Reflouter" : "Révéler"}</button>
            ${rev ? `<button type="button" class="btn btn-sm btn-info-outline" data-action="lightbox" data-id="${esc(slotId)}" data-alt="${esc(altSafe)}">Plein écran</button>` : ""}
            <button type="button" class="btn btn-sm" data-action="pick-img" data-id="${esc(slotId)}">Remplacer</button>
            <button type="button" class="btn btn-sm btn-danger-outline" data-action="del-img" data-id="${esc(slotId)}">Supprimer</button>
          </div>
        </div>`;
    }
    return `
      <div class="img-slot">
        <span class="muted"><strong>${esc(title)} :</strong> non hébergée (droit d'auteur). Ajoute ta propre capture locale ou ouvre la fiche externe.</span>
        <div class="row">
          <button type="button" class="btn btn-sm btn-info-outline" data-action="pick-img" data-id="${esc(slotId)}">+ Ajouter ma capture</button>
          ${wikiUrl ? `<button type="button" class="btn btn-sm" data-action="open-url" data-url="${esc(wikiUrl)}" data-label="Fiche image externe">Voir sur le wiki (avertissement)</button>` : ""}
        </div>
      </div>`;
  }

  function renderSourceBlock(key, sources) {
    if (!sources || !sources.length) return "";
    const rev = revealedSources.has(key);
    if (!rev) return "";
    return `
      <div class="callout callout-info stack-sm">
        ${sources.map((s) => `
          <div>
            <strong>${esc(s.label)}</strong>
            <span class="badge ${s.status === "verifie" ? "badge-ok" : "badge-warn"}">${s.status === "verifie" ? "Vérifié" : "Non vérifié"}</span>
            ${s.note ? `<div class="muted">${esc(s.note)}</div>` : ""}
            <button type="button" class="btn btn-sm btn-info-outline" style="margin-top:4px" data-action="open-url" data-url="${esc(s.url)}" data-label="${esc(s.label)}">Ouvrir la source (avertissement)</button>
          </div>
        `).join("")}
      </div>`;
  }

  function renderGuideCard(item) {
    const checked = has(state.checked_items, item.id);
    const lvl = itemLevel(item);
    const title = lvl >= 2 && item.real_title && item.real_title !== item.safe_title
      ? `${item.safe_title} (${item.real_title})`
      : item.safe_title;
    const howtoText = lvl === 1 ? `Indice vague : ${item.hint}`
      : lvl === 2 ? `Instruction précise : ${item.instruction}`
      : lvl === 3 ? `Explication complète : ${item.instruction}\n\n${item.full_explanation || ""}`
      : "";
    const srcKey = `item:${item.id}`;
    return `
      <article class="card ${item.section === "alert" ? "is-alert" : ""} ${checked ? "is-done" : ""}">
        <div class="card-head">
          <button type="button" class="check-box" role="checkbox" aria-checked="${checked}"
                  aria-label="${checked ? "Décocher" : "Cocher"} : ${esc(item.safe_title)}"
                  data-action="toggle-item" data-id="${esc(item.id)}">${checked ? "✓" : ""}</button>
          <div style="flex:1;min-width:0">
            <h3 class="item-title">${esc(title)}</h3>
            <div class="badges">
              ${item.missable ? `<span class="badge badge-danger">▲ Ratable</span>` : ""}
              ${item.persists_ng_plus ? `<span class="badge badge-info">↺ Gardé NG+</span>` : ""}
              ${!item.verified ? `<span class="badge badge-warn">? Non vérifié</span>` : `<span class="badge badge-ok">✓ Vérifié</span>`}
            </div>
          </div>
        </div>
        ${lvl > 0 ? `<div class="callout">${esc(howtoText)}</div>` : ""}
        ${lvl >= 2 ? renderImageSlot(`item:${item.id}`, `Illustration sans spoil — ${item.safe_title}`, item.sources?.[0]?.url || "") : ""}
        ${renderSourceBlock(srcKey, item.sources)}
        <div class="row">
          <button type="button" class="btn btn-sm" style="flex:1" aria-pressed="${lvl > 0}" data-action="cycle-item" data-id="${esc(item.id)}">
            Comment faire (${LEVEL_NAMES[lvl]})
          </button>
          <button type="button" class="btn btn-sm" aria-pressed="${revealedSources.has(srcKey)}" data-action="toggle-src" data-id="${esc(srcKey)}">
            ${revealedSources.has(srcKey) ? "Masquer source" : "Source"}
          </button>
        </div>
      </article>`;
  }

  function renderHeader() {
    const g = gameData();
    $("#game-select").value = state.game;
    const fc = computeForecast(g);
    $("#progress-label").textContent = `${fc.done} / ${fc.total} trophées (${Math.round(fc.pct)} %)`;
    $("#estimate-label").textContent = fc.maxH === 0 ? "Platine atteint !" : `Reste est. ${fc.minH}–${fc.maxH} h`;
    $("#progress-fill").style.width = `${Math.min(100, fc.pct)}%`;
    $(".progress-bar").setAttribute("aria-valuenow", String(Math.round(fc.pct)));
    updateUndoBtn();
    document.querySelectorAll(".nav-btn").forEach((b) => {
      if (b.dataset.tab === state.tab) b.setAttribute("aria-current", "page");
      else b.removeAttribute("aria-current");
    });
    document.querySelectorAll(".view").forEach((v) => { v.hidden = v.id !== `view-${state.tab}`; });
  }

  function renderGuide() {
    const g = gameData();
    const z = activeZone();
    const isVisited = has(state.visited_zones, z.id);
    const sections = [
      ["alert", "1. Alertes — Ratables & points de non-retour", "sec-alert"],
      ["todo", "2. À faire avant de partir", "sec-todo"],
      ["pickup", "3. À ramasser — Objets, sorts, matériaux, serments", "sec-pickup"],
      ["npc", "4. PNJ à voir & ce qu'il ne faut pas faire", "sec-npc"],
      ["tip", "5. Astuces — Combat, exploration, farm, gain de temps", "sec-tip"],
      ["build", "6. Conseil de build pour ce moment", "sec-build"]
    ];

    const html = `
      <h1 id="guide-heading" class="view-title">${esc(g.meta.title)}</h1>
      <div class="row row-eq" role="group" aria-label="Choisir le cycle">
        ${[1, 2, 3].map((c) => `
          <button type="button" class="btn" aria-pressed="${state.cycle === c}" data-action="set-cycle" data-val="${c}">
            ${c === 1 ? "NG" : c === 2 ? "NG+" : "NG++"}
          </button>`).join("")}
      </div>

      <div class="card">
        <label for="zone-select" class="muted"><strong>Lieu actuel</strong> (les zones non visitées restent masquées)</label>
        <select id="zone-select" class="input" aria-label="Choisir la zone">
          ${g.zones.map((zo) => `
            <option value="${esc(zo.id)}" ${zo.id === z.id ? "selected" : ""}>
              ${has(state.visited_zones, zo.id) ? "✓ " : "○ "}${esc(zoneDisplayName(zo))}
            </option>`).join("")}
        </select>
        <div class="row">
          <button type="button" class="btn btn-sm" aria-pressed="${isVisited}" data-action="toggle-visited" data-id="${esc(z.id)}">
            ${isVisited ? "✓ Zone visitée / débloquée" : "Marquer visitée"}
          </button>
          <button type="button" class="btn btn-sm" data-action="toggle-zone-name" data-id="${esc(z.id)}">
            ${revealedZones.has(z.id) ? "Remasquer le nom" : "Révéler le nom"}
          </button>
          <button type="button" class="btn btn-sm" aria-pressed="${state.filter_missable}" data-action="toggle-filter" data-val="missable">
            ▲ Ratables
          </button>
          <button type="button" class="btn btn-sm" aria-pressed="${state.filter_remaining}" data-action="toggle-filter" data-val="remaining">
            ○ Restant
          </button>
        </div>
        <button type="button" class="btn btn-sm btn-info-outline" data-action="goto-map">⌖ Ouvrir la carte de ce lieu</button>
      </div>

      ${sections.map(([key, title, cls]) => {
        const items = z.items
          .filter((it) => it.section === key)
          .filter((it) => !it.cycles || !it.cycles.length || it.cycles.includes(state.cycle))
          .filter((it) => !state.filter_missable || it.missable)
          .filter((it) => !state.filter_remaining || !has(state.checked_items, it.id));
        return `
          <div class="stack-sm">
            <h2 class="section-title ${cls}">${esc(title)}</h2>
            ${items.length ? items.map(renderGuideCard).join("") : `<p class="muted">Rien à afficher ici pour ces filtres.</p>`}
          </div>`;
      }).join("")}
    `;
    $("#view-guide").innerHTML = html;
  }

  function pinSvgShape(p, done) {
    const cls = `pin-shape ${done ? "pin-done" : `pin-${p.type}`}`;
    if (p.type === "danger") {
      return `<polygon class="${cls}" points="${p.x},${p.y - 4.2} ${p.x + 4.1},${p.y + 3.4} ${p.x - 4.1},${p.y + 3.4}" />`;
    }
    if (p.type === "item") {
      return `<polygon class="${cls}" points="${p.x},${p.y - 4.2} ${p.x + 4},${p.y} ${p.x},${p.y + 4.2} ${p.x - 4},${p.y}" />`;
    }
    if (p.type === "fire") {
      return `<rect class="${cls}" x="${p.x - 3.6}" y="${p.y - 3.6}" width="7.2" height="7.2" rx="1.2" />`;
    }
    return `<circle class="${cls}" cx="${p.x}" cy="${p.y}" r="3.9" />`;
  }

  function renderMap() {
    const g = gameData();
    const availableZones = state.map_show_locked
      ? g.zones
      : g.zones.filter((zo, idx) => idx === 0 || has(state.visited_zones, zo.id));
    let z = availableZones.find((zo) => zo.id === activeZoneId()) || availableZones[0] || g.zones[0];
    if (state.zone_by_game[state.game] !== z.id) {
      state.zone_by_game[state.game] = z.id;
      saveState();
    }
    const map = g.maps[z.id];
    const floorIdx = Math.min(state.floor_idx, map.floors.length - 1);
    const floor = map.floors[floorIdx];
    const pins = floor.pins.filter((p) => state.map_filters[p.type]);

    const typeMeta = {
      fire: ["■", "Feu"],
      item: ["◆", "Objet"],
      npc: ["●", "PNJ"],
      danger: ["▲", "Danger"]
    };

    const html = `
      <h1 id="map-heading" class="view-title">Carte — ${esc(zoneDisplayName(z))}</h1>
      <div class="callout callout-warn">
        <strong>Schéma non contractuel :</strong> ${esc(map.schematic_note)}
      </div>

      <div class="card">
        <label for="map-zone-select" class="muted"><strong>Zones débloquées</strong></label>
        <select id="map-zone-select" class="input">
          ${availableZones.map((zo) => `<option value="${esc(zo.id)}" ${zo.id === z.id ? "selected" : ""}>${esc(zoneDisplayName(zo))}</option>`).join("")}
        </select>
        <label class="row muted" style="cursor:pointer">
          <input type="checkbox" id="chk-show-locked" ${state.map_show_locked ? "checked" : ""}>
          <span>Afficher aussi les zones pas encore débloquées (nom masqué « Zone N »)</span>
        </label>

        ${map.floors.length > 1 ? `
          <div class="row" role="tablist" aria-label="Niveaux de la zone">
            ${map.floors.map((fl, i) => `
              <button type="button" class="btn btn-sm" role="tab" aria-selected="${i === floorIdx}" aria-pressed="${i === floorIdx}" data-action="set-floor" data-val="${i}">
                Étage ${i + 1} : ${esc(fl.label)}
              </button>`).join("")}
          </div>` : ""}

        <div class="row" role="group" aria-label="Filtres de points">
          ${Object.entries(typeMeta).map(([t, [sym, lbl]]) => `
            <button type="button" class="btn btn-sm" aria-pressed="${!!state.map_filters[t]}" data-action="toggle-map-filter" data-val="${t}">
              ${sym} ${lbl}
            </button>`).join("")}
          <button type="button" class="btn btn-sm btn-info-outline" aria-pressed="${state.map_text_mode}" data-action="toggle-map-text">
            ${state.map_text_mode ? "⌖ Voir le schéma" : "☰ Liste textuelle (AA)"}
          </button>
        </div>
      </div>

      <div class="map-grid">
        <div class="card">
          ${state.map_text_mode ? `
            <h2 class="section-title">Liste textuelle accessible — ${esc(floor.label)}</h2>
            <div class="stack-sm">
              ${pins.length ? pins.map((p) => {
                const done = p.related_item_id && has(state.checked_items, p.related_item_id);
                const [sym, lbl] = typeMeta[p.type];
                return `
                  <button type="button" class="btn" style="justify-content:flex-start;text-align:left" data-action="open-pin" data-zone="${esc(z.id)}" data-floor="${floorIdx}" data-num="${p.num}">
                    <span>${done ? "✓" : sym} <strong>#${p.num}</strong> [${lbl}] ${esc(p.safe_title)} ${p.verified ? "" : "(non vérifié)"}</span>
                  </button>`;
              }).join("") : `<p class="muted">Aucun pin pour ces filtres.</p>`}
            </div>
          ` : `
            <div class="row" style="justify-content:space-between">
              <span class="muted"><strong>${esc(floor.label)}</strong> (zoom/glisser ou boutons)</span>
              <div class="row">
                <button type="button" class="btn btn-sm" data-action="map-zoom" data-val="in" aria-label="Zoomer">+</button>
                <button type="button" class="btn btn-sm" data-action="map-zoom" data-val="out" aria-label="Dézoomer">−</button>
                <button type="button" class="btn btn-sm" data-action="map-zoom" data-val="reset" aria-label="Réinitialiser le zoom">100%</button>
              </div>
            </div>
            <div id="map-viewport" class="map-viewport" aria-label="Carte schématique interactive de ${esc(zoneDisplayName(z))}">
              <div id="map-stage" class="map-stage" style="transform: translate(${mapPanX}px, ${mapPanY}px) scale(${mapZoom})">
                <svg class="map-svg" viewBox="0 0 100 90" role="img" aria-label="Schéma vue de dessus non contractuel — ${esc(floor.label)}">
                  ${(floor.shapes || []).map((s) => `
                    <rect class="map-room" x="${s.x}" y="${s.y}" width="${s.w}" height="${s.h}" rx="2" />
                    <text class="map-room-label" x="${s.x + s.w / 2}" y="${s.y + s.h / 2}">${esc(s.lbl)}</text>
                  `).join("")}
                  ${pins.map((p) => {
                    const done = p.related_item_id && has(state.checked_items, p.related_item_id);
                    return `
                      <g class="pin-btn" tabindex="0" role="button"
                         aria-label="Pin ${p.num}, ${typeMeta[p.type][1]}, ${esc(p.safe_title)}${done ? ', fait' : ''}"
                         data-action="open-pin" data-zone="${esc(z.id)}" data-floor="${floorIdx}" data-num="${p.num}">
                        ${pinSvgShape(p, done)}
                        <text class="pin-num" x="${p.x}" y="${p.y + 0.3}">${p.num}</text>
                      </g>`;
                  }).join("")}
                </svg>
              </div>
            </div>
            <div class="legend">
              <span>■ Feu</span><span>◆ Objet</span><span>● PNJ</span><span>▲ Danger</span><span>Gris = fait</span>
            </div>
          `}
        </div>

        <div class="card">
          <h2 class="section-title sec-pickup">Carte de référence (côte à côte)</h2>
          <p class="muted">Aucune carte protégée n'est hébergée dans ce fichier. Ajoute ta propre capture vue de dessus (elle reste uniquement sur ton appareil, floutée jusqu'au toucher) pour comparer côte à côte avec le schéma.</p>
          ${renderImageSlot(`map:${z.id}`, `Carte de référence — ${z.safe_label}`, map.reference_map_url, "Carte de référence")}
        </div>
      </div>
    `;
    $("#view-map").innerHTML = html;
    bindMapGestures();
  }

  function bindMapGestures() {
    const vp = $("#map-viewport");
    const stage = $("#map-stage");
    if (!vp || !stage) return;
    const apply = () => { stage.style.transform = `translate(${mapPanX}px, ${mapPanY}px) scale(${mapZoom})`; };
    const pointers = new Map();
    let startDist = 0, startZoom = 1, lastX = 0, lastY = 0;

    vp.addEventListener("pointerdown", (e) => {
      if (e.target.closest(".pin-btn")) return;
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      lastX = e.clientX; lastY = e.clientY;
      if (pointers.size === 2) {
        const [a, b] = Array.from(pointers.values());
        startDist = Math.hypot(a.x - b.x, a.y - b.y);
        startZoom = mapZoom;
      }
      vp.setPointerCapture(e.pointerId);
    });
    vp.addEventListener("pointermove", (e) => {
      if (!pointers.has(e.pointerId)) return;
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pointers.size === 2) {
        const [a, b] = Array.from(pointers.values());
        const d = Math.hypot(a.x - b.x, a.y - b.y);
        if (startDist > 0) mapZoom = Math.max(0.8, Math.min(3.5, startZoom * (d / startDist)));
      } else {
        mapPanX += e.clientX - lastX;
        mapPanY += e.clientY - lastY;
        lastX = e.clientX; lastY = e.clientY;
      }
      apply();
    });
    const end = (e) => pointers.delete(e.pointerId);
    vp.addEventListener("pointerup", end);
    vp.addEventListener("pointercancel", end);
    vp.addEventListener("wheel", (e) => {
      e.preventDefault();
      mapZoom = Math.max(0.8, Math.min(3.5, mapZoom + (e.deltaY < 0 ? 0.2 : -0.2)));
      apply();
    }, { passive: false });
  }

  function openPinDialog(zoneId, floorIdx, num) {
    const g = gameData();
    const map = g.maps[zoneId];
    const p = map?.floors?.[floorIdx]?.pins?.find((x) => x.num === Number(num));
    if (!p) return;
    const itemId = p.related_item_id;
    const done = itemId && has(state.checked_items, itemId);
    const rev = itemId && itemLevels.get(itemId) >= 2;
    const title = rev ? `${p.safe_title} (${p.real_title})` : p.safe_title;

    $("#dlg-pin-title").textContent = `Pin #${p.num} — ${p.safe_title}`;
    $("#dlg-pin-body").innerHTML = `
      <div class="badges">
        <span class="badge ${p.verified ? "badge-ok" : "badge-warn"}">${p.verified ? "✓ Vérifié (2 sources)" : "? Non vérifié"}</span>
        ${done ? `<span class="badge badge-ok">✓ Fait</span>` : ""}
      </div>
      <p><strong>Nom :</strong> ${rev ? esc(title) : `${esc(p.safe_title)} (nom exact masqué)`}</p>
      <p class="callout">${esc(p.howto)}</p>
      ${renderImageSlot(`pin:${zoneId}:${p.num}`, p.image_alt_safe || `Image du pin ${p.num}`, p.image_ref_url)}
      ${itemId ? `
        <button type="button" class="btn ${done ? "" : "btn-primary"}" data-action="toggle-item-in-pin" data-id="${esc(itemId)}" data-zone="${esc(zoneId)}" data-floor="${floorIdx}" data-num="${p.num}">
          ${done ? "✓ Fait (toucher pour décocher)" : "Marquer comme fait"}
        </button>` : ""}
      <button type="button" class="btn btn-sm" data-action="reveal-pin-name" data-zone="${esc(zoneId)}" data-floor="${floorIdx}" data-num="${p.num}">
        ${rev ? "Masquer le nom exact" : "Révéler le nom exact"}
      </button>
      ${renderSourceBlock(`pin:${zoneId}:${p.num}`, p.sources)}
      <button type="button" class="btn btn-sm" data-action="toggle-src-in-pin" data-key="pin:${esc(zoneId)}:${p.num}" data-zone="${esc(zoneId)}" data-floor="${floorIdx}" data-num="${p.num}">
        ${revealedSources.has(`pin:${zoneId}:${p.num}`) ? "Masquer source" : "Source"}
      </button>
    `;
    const dlg = $("#dlg-pin");
    if (!dlg.open) dlg.showModal();
  }

  function renderTrophies() {
    const g = gameData();
    const fc = computeForecast(g);
    const list = g.trophies.filter((t) => !state.trophy_missable || t.missable);

    $("#view-trophies").innerHTML = `
      <h1 id="trophies-heading" class="view-title">Trophées — ${esc(g.meta.title)}</h1>
      <div class="card">
        <p><strong>${fc.done} / ${fc.total} trophées obtenus (${Math.round(fc.pct)} %)</strong> • ${esc(g.meta.total_trophies)} au total (${g.meta.platinum_count} Platine, ${g.meta.gold_count} Or, ${g.meta.silver_count} Argent, ${g.meta.bronze_count} Bronze)</p>
        <p class="muted">Cocher un trophée adapte automatiquement ce qui est masqué (désactivable dans Plus → Profil).</p>
        <button type="button" class="btn btn-sm" aria-pressed="${state.trophy_missable}" data-action="toggle-trophy-missable">
          ▲ ${state.trophy_missable ? "Filtre actif : RATABLES uniquement" : "Filtrer : RATABLES uniquement"}
        </button>
      </div>

      ${list.map((t) => {
        const obtained = has(state.obtained_trophies, t.id);
        const rev = revealedTrophies.has(t.id) || (state.auto_unmask && obtained);
        const lvl = itemLevels.get(`tr:${t.id}`) || 0;
        const srcKey = `tr:${t.id}`;
        return `
          <article class="card ${obtained ? "is-done" : ""}">
            <div class="card-head">
              <button type="button" class="check-box" role="checkbox" aria-checked="${obtained}"
                      aria-label="${obtained ? "Décocher" : "Cocher"} trophée ${esc(t.safe_label)}"
                      data-action="toggle-trophy" data-id="${esc(t.id)}">${obtained ? "✓" : ""}</button>
              <div style="flex:1;min-width:0">
                <h3 class="item-title">${rev ? `${esc(t.name_fr)} (${esc(t.name_en)})${t.name_fr_verified ? "" : " [nom FR non vérifié PSN]"}` : esc(t.safe_label)}</h3>
                <div class="badges">
                  <span class="badge">${esc(t.grade.toUpperCase())}</span>
                  ${t.missable ? `<span class="badge badge-danger">▲ Ratable</span>` : ""}
                  <span class="badge badge-info">Cycle min : ${t.cycle_min === 1 ? "NG" : t.cycle_min === 2 ? "NG+" : "NG++"}</span>
                </div>
                <p class="muted">${rev ? esc(t.description_full) : esc(t.description_safe)}</p>
              </div>
            </div>
            ${lvl > 0 ? `<div class="callout">${esc(lvl === 1 ? t.how_to_hint : lvl === 2 ? t.how_to_precise : t.how_to_full)}</div>` : ""}
            ${renderSourceBlock(srcKey, t.sources)}
            <div class="row">
              <button type="button" class="btn btn-sm" data-action="toggle-trophy-rev" data-id="${esc(t.id)}">${rev ? "Masquer" : "Révéler"}</button>
              <button type="button" class="btn btn-sm" style="flex:1" data-action="cycle-item" data-id="tr:${esc(t.id)}">Comment faire (${LEVEL_NAMES[lvl]})</button>
              <button type="button" class="btn btn-sm" data-action="toggle-src" data-id="${esc(srcKey)}">${revealedSources.has(srcKey) ? "Masq. src" : "Source"}</button>
            </div>
          </article>`;
      }).join("")}
    `;
  }

  function computeBuildAdvice(g) {
    const mode = state.online_meta ? "online" : "solo";
    const guides = g.builds.guides;
    const guide = guides
      .filter((x) => x.meta_mode === mode)
      .sort((a, b) => {
        const sa = a.style_tags.filter((t) => state.preferred_styles.includes(t)).length;
        const sb = b.style_tags.filter((t) => state.preferred_styles.includes(t)).length;
        return sb - sa;
      })[0] || guides[0];

    const bestClass = g.builds.classes.slice().sort((a, b) => {
      const score = (c) => state.preferred_styles.reduce((acc, s) => {
        const idx = c.best_for_styles.indexOf(s);
        return acc + (idx === 0 ? 120 : idx > 0 ? 90 : 0);
      }, 20 - Math.min(20, c.level));
      return score(b) - score(a);
    })[0];

    const gift = g.builds.gifts.find((x) => x.recommended_for_platinum) || g.builds.gifts[0];
    const bi = state.build_input;
    const stageKey = state.cycle >= 2 ? "ng_plus" : bi.level <= 25 ? "debut" : bi.level <= 60 ? "milieu" : "fin";
    const tier = guide.tiers.find((t) => t.stage === stageKey) || guide.tiers[guide.tiers.length - 1];
    const valFor = (lbl) => {
      const l = lbl.toUpperCase();
      if (l.includes("VIT")) return bi.vit;
      if (l.includes("END")) return bi.end;
      if (l.includes("ATT") || l.includes("VOL")) return bi.att;
      if (l.includes("FOR") && l.includes("DEX")) return Math.max(bi.str_stat, bi.dex);
      if (l.includes("INT") && l.includes("FOI")) return Math.max(bi.int_stat, bi.fai);
      if (l.includes("FOR")) return bi.str_stat;
      if (l.includes("DEX")) return bi.dex;
      if (l.includes("INT")) return bi.int_stat;
      if (l.includes("FOI")) return bi.fai;
      if (l.includes("ADP") || l.includes("RES")) return bi.res;
      return bi.level;
    };
    const nextPts = tier.priorities.filter((p) => valFor(p.stat) < p.target).map((p) =>
      `• ${p.stat} (${valFor(p.stat)} → ${p.target}) : ${p.reason}`
    );
    if (!nextPts.length) nextPts.push("• Seuils atteints pour ce palier ! Prépare surtout tes améliorations d'arme.");
    return { guide, bestClass, gift, tier, nextPts };
  }

  function renderBuild() {
    const g = gameData();
    const bi = state.build_input;
    const adv = computeBuildAdvice(g);
    const styles = [["melee", "Corps à corps"], ["shield", "Bouclier"], ["magic", "Magie"], ["ranged", "Distance"]];

    $("#view-build").innerHTML = `
      <h1 id="build-heading" class="view-title">Build & Méta — ${esc(g.builds.game_version)}</h1>
      <div class="row row-eq">
        <button type="button" class="btn" aria-pressed="${!state.online_meta}" data-action="set-meta" data-val="solo">Méta SOLO (histoire)</button>
        <button type="button" class="btn" aria-pressed="${state.online_meta}" data-action="set-meta" data-val="online">Méta EN LIGNE</button>
      </div>

      <div class="card">
        <h2 class="section-title">Tes préférences (coche pour adapter)</h2>
        <div class="row row-eq">
          ${styles.map(([k, lbl]) => `
            <button type="button" class="btn btn-sm" aria-pressed="${state.preferred_styles.includes(k)}" data-action="toggle-style" data-val="${k}">${lbl}</button>`).join("")}
        </div>
      </div>

      <form id="build-form" class="card">
        <h2 class="section-title">Tes statistiques actuelles</h2>
        <div class="grid-stats">
          ${[["level","Niv."],["vit","VIT"],["att","VOL"],["end","END"],["str_stat","FOR"],["dex","DEX"],["res","RES/ADP"],["int_stat","INT"],["fai","FOI"]].map(([k, lbl]) => `
            <label class="stack-sm">
              <span class="muted">${lbl}</span>
              <input class="input" type="number" min="1" max="999" name="${k}" value="${esc(bi[k])}">
            </label>`).join("")}
        </div>
        <label class="stack-sm">
          <span class="muted">Arme actuelle (optionnel)</span>
          <input class="input" type="text" name="weapon" value="${esc(bi.weapon)}" placeholder="Ex: épée droite +5">
        </label>
        <button type="submit" class="btn btn-primary">Recalculer mes prochains points</button>
      </form>

      <div class="card">
        <h2 class="section-title sec-build">${esc(adv.guide.label)}</h2>
        <p>${esc(adv.guide.summary_safe)}</p>
        <p class="text-ok"><strong>Classe recommandée :</strong> ${esc(adv.bestClass.name_fr)} (${esc(adv.bestClass.name_en)}) — ${esc(adv.bestClass.why_recommended)}</p>
        <p class="text-info"><strong>Cadeau conseillé :</strong> ${esc(adv.gift.name_fr)} (${esc(adv.gift.name_en)}) — ${esc(adv.gift.caution)}</p>
        <div class="callout"><strong>Prochains points conseillés (${esc(adv.tier.stage_label)}) :</strong>\n${esc(adv.nextPts.join("\n"))}</div>
        <div class="callout callout-warn"><strong>Priorité d'amélioration :</strong>\n${esc(adv.tier.upgrade_priority)}</div>
        <div class="callout"><strong>Équipement :</strong>\n${revealedBuildGear ? esc(adv.tier.gear_safe + "\n[Révélé] " + adv.tier.gear_spoiler) : esc(adv.tier.gear_safe + " (noms exacts masqués)")}</div>
        <button type="button" class="btn btn-sm" data-action="toggle-build-gear">${revealedBuildGear ? "Remasquer l'équipement exact" : "Révéler l'équipement exact"}</button>
        <p class="muted"><strong>Alternatives :</strong> ${esc(adv.guide.alternatives.join(" | "))}</p>
        <p class="text-danger"><strong>Divergences entre sources :</strong> ${esc(adv.guide.source_divergences.join(" | "))}</p>
        ${renderSourceBlock("build:main", adv.guide.sources)}
        <button type="button" class="btn btn-sm" data-action="toggle-src" data-id="build:main">${revealedSources.has("build:main") ? "Masquer source" : "Source"}</button>
      </div>
    `;
  }

  function renderMore() {
    const g = gameData();
    const fc = computeForecast(g);
    const tabs = [
      ["forecast", "Prévisions & NG+"],
      ["lore", "Histoire"],
      ["images", "Images manquantes"],
      ["settings", "Profil & Accessibilité"],
      ["sources", "Fiabilité"]
    ];
    let body = "";

    if (state.more_subtab === "forecast") {
      body = `
        <div class="card">
          <h2 class="section-title">Estimations (non garanties) & calcul</h2>
          <p><strong>Temps restant estimé :</strong> ${fc.maxH === 0 ? "Platine atteint !" : `${fc.minH}–${fc.maxH} h`}</p>
          <p class="muted">Calcul : plage de base ${g.planning.base_estimate_hours_min}–${g.planning.base_estimate_hours_max} h × (${fc.total - fc.done}/${fc.total} trophées restants) × facteur mode ${fc.onlineFactor.toFixed(2)}. Temps saisi : ${state.hours_played} h. ${esc(fc.modeLabel)}.</p>
          <p class="callout">${esc(g.planning.estimate_explanation)}</p>
        </div>

        <div class="card">
          <h2 class="section-title sec-pickup">Feuille de route dynamique</h2>
          ${g.planning.roadmap_steps.map((r) => `
            <div class="callout">
              <strong>${esc(r.title)}</strong> (~${state.has_ps_plus && state.has_coop_help ? r.estimated_hours_coop : r.estimated_hours_solo} h est.)\n${esc(r.detail_safe)}\n${esc(state.has_ps_plus ? r.notes_ps_plus : "Sans PS Plus : 100 % faisable hors ligne.")}
            </div>`).join("")}
        </div>

        <div class="card">
          <h2 class="section-title sec-alert">Ressources de boss à ne pas gaspiller</h2>
          ${g.planning.boss_souls.map((bs) => {
            const rev = revealedBossSouls.has(bs.id);
            return `
              <div class="callout callout-danger stack-sm">
                <strong>${esc(rev ? `${bs.safe_label} (${bs.real_name})` : bs.safe_label)} [×${bs.copies_needed}]</strong>
                <div>${bs.uses.map((u) => `Cycle ${u.cycle} : ${esc(rev ? u.reward_spoiler : u.reward_safe)} — ${esc(u.base_weapon_required)}`).join("\n")}</div>
                <button type="button" class="btn btn-sm" data-action="toggle-bs" data-id="${esc(bs.id)}">${rev ? "Masquer" : "Révéler"}</button>
              </div>`;
          }).join("")}
        </div>

        <div class="card">
          <h2 class="section-title sec-tip">Liste de contrôle avant NG+</h2>
          ${g.planning.pre_ng_plus_checklist.map((c) => {
            const chk = has(state.ng_checklist, c.id);
            return `
              <button type="button" class="btn" role="checkbox" aria-checked="${chk}" style="justify-content:flex-start;text-align:left" data-action="toggle-ng" data-id="${esc(c.id)}">
                <span>${chk ? "✓" : "○"} <strong>${esc(c.safe_title)}</strong> — ${esc(c.instruction)}</span>
              </button>`;
          }).join("")}
          <p class="text-ok"><strong>Conservé en NG+ :</strong> ${esc(g.planning.ng_plus_kept.join(" • "))}</p>
          <p class="text-danger"><strong>Perdu en NG+ :</strong> ${esc(g.planning.ng_plus_lost.join(" • "))}</p>
        </div>

        <div class="card">
          <h2 class="section-title sec-pickup">Rappels copie de sauvegarde PS4 / PS5</h2>
          ${g.planning.save_backup_methods.map((m) => `
            <div class="callout callout-info">
              <strong>${esc(m.console)} — ${esc(m.method)}</strong> (${m.requires_ps_plus ? "PS Plus requis" : "Gratuit sans PS Plus"})\n${m.steps.map((s, i) => `${i + 1}. ${esc(s)}`).join("\n")}\nLimites : ${esc(m.limits)}
            </div>`).join("")}
        </div>`;
    } else if (state.more_subtab === "lore") {
      const seen = new Set(state.seen_lore_ids);
      const seenEntries = g.lore.entries.filter((e) => seen.has(e.id));
      const glossary = g.lore.glossary.filter((gl) => gl.unlock_by_lore_ids.some((id) => seen.has(id)));
      body = `
        <div class="card">
          <h2 class="section-title">Comprendre l'histoire (zéro spoil futur)</h2>
          <p class="muted">${esc(g.lore.general_note)}</p>
          <button type="button" class="btn btn-sm" aria-pressed="${state.lore_detail}" data-action="toggle-lore-detail">
            Mode : ${state.lore_detail ? "EN DÉTAIL" : "EN BREF"} (toucher pour changer)
          </button>
          <div class="callout callout-warn"><strong>L'histoire jusqu'ici</strong>\n${seenEntries.length ? esc(seenEntries.map((e) => `• ${e.safe_label} : ${e.brief}`).join("\n\n")) : "Coche ci-dessous ton premier moment vu."}</div>
        </div>
        ${g.lore.entries.map((e) => {
          const isSeen = seen.has(e.id);
          const unlocked = isSeen && e.requires_seen_ids.every((d) => seen.has(d));
          const srcKey = `lore:${e.id}`;
          return `
            <article class="card ${isSeen ? "is-done" : ""}">
              <button type="button" class="btn" role="checkbox" aria-checked="${isSeen}" style="justify-content:flex-start;text-align:left" data-action="toggle-lore" data-id="${esc(e.id)}">
                <span>${isSeen ? "✓" : "○"} Je l'ai vu — ${esc(e.safe_label)}</span>
              </button>
              ${isSeen && !unlocked ? `<p class="text-danger">Verrouillé pour éviter tout spoil : coche d'abord les moments précédents.</p>` : ""}
              ${unlocked ? `
                <p>${esc(state.lore_detail ? e.detail : e.brief)}</p>
                <p class="text-ok"><strong>Faits :</strong> ${esc(e.facts.join(" • "))}</p>
                ${e.deductions.length ? `<p class="text-info"><strong>Déductions :</strong> ${esc(e.deductions.join(" • "))}</p>` : ""}
                ${e.theories.length ? `<p style="color:var(--npc)"><strong>Théories de fans :</strong> ${esc(e.theories.join(" • "))}</p>` : ""}
                ${renderImageSlot(`lore:${e.id}`, `Illustration sans spoil — ${e.safe_label}`, e.sources?.[0]?.url || "")}
                ${renderSourceBlock(srcKey, e.sources)}
                <button type="button" class="btn btn-sm" data-action="toggle-src" data-id="${esc(srcKey)}">${revealedSources.has(srcKey) ? "Masquer source" : "Source"}</button>
              ` : ""}
            </article>`;
        }).join("")}
        <div class="card">
          <h2 class="section-title sec-pickup">Lexique progressif</h2>
          ${glossary.length ? glossary.map((gl) => `<p><strong>${esc(gl.term)}</strong> [${esc(gl.certainty)}] : ${esc(gl.definition)}</p>`).join("") : `<p class="muted">Aucun terme débloqué pour l'instant.</p>`}
        </div>`;
    } else if (state.more_subtab === "images") {
      const missing = g.missing_images.filter((m) => !localImagesCache.has(m.id));
      const added = g.missing_images.filter((m) => localImagesCache.has(m.id));
      body = `
        <div class="card">
          <h2 class="section-title">Mes captures & liste des images manquantes</h2>
          <p class="muted">Aucune image protégée des jeux ou wikis n'est hébergée dans ce fichier. Toutes tes captures ajoutées restent <strong>strictement sur ton appareil (IndexedDB)</strong>, compressées automatiquement, floutées jusqu'au toucher et agrandissables en plein écran.</p>
          <p><strong>Images locales ajoutées :</strong> ${added.length} · <strong>Manquantes :</strong> ${missing.length}</p>
        </div>
        ${missing.slice(0, 40).map((m) => `
          <div class="card">
            <strong>${esc(m.safe_label)}</strong> <span class="badge">${esc(m.kind)}</span>
            <div class="row">
              <button type="button" class="btn btn-sm btn-info-outline" data-action="pick-img" data-id="${esc(m.id)}">+ Ajouter ma capture</button>
              ${m.wiki_url ? `<button type="button" class="btn btn-sm" data-action="open-url" data-url="${esc(m.wiki_url)}" data-label="Fiche externe">Lien wiki (avertissement)</button>` : ""}
            </div>
          </div>`).join("")}
        ${missing.length > 40 ? `<p class="muted">… et ${missing.length - 40} autres emplacements (accessibles directement depuis chaque carte du Guide, de la Carte et de l'Histoire).</p>` : ""}`;
    } else if (state.more_subtab === "settings") {
      const curScheme = localStorage.getItem("ds_web_color_scheme") || "system";
      const curScale = localStorage.getItem("ds_web_font_scale") || "1";
      const curMotion = localStorage.getItem("ds_web_reduce_motion") === "1";
      body = `
        <div class="card">
          <h2 class="section-title">Profil joueur (sauvegarde immédiate)</h2>
          <div class="row row-eq">
            <button type="button" class="btn" aria-pressed="${state.console === "PS5"}" data-action="set-console" data-val="PS5">PS5</button>
            <button type="button" class="btn" aria-pressed="${state.console === "PS4"}" data-action="set-console" data-val="PS4">PS4</button>
          </div>
          <label class="row" style="cursor:pointer"><input type="checkbox" id="chk-ps-plus" ${state.has_ps_plus ? "checked" : ""}><span>J'ai PlayStation Plus (adapte cloud & feuille de route)</span></label>
          <label class="row" style="cursor:pointer"><input type="checkbox" id="chk-coop" ${state.has_coop_help ? "checked" : ""}><span>Quelqu'un peut m'aider en ligne</span></label>
          <label class="row" style="cursor:pointer"><input type="checkbox" id="chk-auto-unmask" ${state.auto_unmask ? "checked" : ""}><span>Démasquer automatiquement ce qui correspond aux trophées/zones déjà validés</span></label>
          <label class="stack-sm"><span class="muted">Heures déjà jouées</span><div class="row-nowrap"><input id="inp-hours" class="input" type="number" step="0.5" min="0" value="${esc(state.hours_played)}"><button type="button" class="btn btn-primary" data-action="save-hours">OK</button></div></label>
        </div>

        <div class="card">
          <h2 class="section-title sec-pickup">Affichage & Accessibilité (WCAG 2.2 AA)</h2>
          <div class="row row-eq" role="group" aria-label="Thème de couleur">
            <button type="button" class="btn btn-sm" aria-pressed="${curScheme === "system"}" data-action="set-scheme" data-val="system">Système</button>
            <button type="button" class="btn btn-sm" aria-pressed="${curScheme === "dark"}" data-action="set-scheme" data-val="dark">Sombre</button>
            <button type="button" class="btn btn-sm" aria-pressed="${curScheme === "light"}" data-action="set-scheme" data-val="light">Clair</button>
          </div>
          <div class="row row-eq" role="group" aria-label="Taille du texte">
            ${[["0.9","90%"],["1","100%"],["1.15","115%"],["1.3","130%"]].map(([v, lbl]) => `
              <button type="button" class="btn btn-sm" aria-pressed="${curScale === v}" data-action="set-scale" data-val="${v}">A ${lbl}</button>`).join("")}
          </div>
          <label class="row" style="cursor:pointer"><input type="checkbox" id="chk-reduce-motion" ${curMotion ? "checked" : ""}><span>Réduire les animations</span></label>
          <p class="muted">Raccourcis clavier : <code>Ctrl+Z</code> annuler · <code>M</code> tout masquer · <code>Échap</code> fermer.</p>
        </div>

        <div class="card">
          <h2 class="section-title">Sauvegarde locale, export & import (sans compte)</h2>
          <p class="muted">Tout est sauvegardé instantanément sur cet appareil (<code>localStorage</code>) dès chaque changement.</p>
          <div class="row">
            <button type="button" class="btn btn-primary" data-action="export-json">Exporter JSON (fichier + texte)</button>
            <button type="button" class="btn" data-action="preview-import">Vérifier import ci-dessous</button>
          </div>
          <textarea id="export-textarea" class="input" placeholder="Contenu JSON exporté ou à importer..."></textarea>
        </div>`;
    } else {
      body = `
        <div class="card">
          <h2 class="section-title">Rapport de fiabilité — ${esc(g.meta.title)}</h2>
          <p>${esc(g.meta.french_names_note)}</p>
          <p><strong>Points non vérifiés :</strong></p>
          <ul>${g.meta.non_verified_points.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
          <p><strong>Contradictions / écarts signalés :</strong></p>
          <ul>${g.meta.contradictions.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>
          ${renderSourceBlock("meta:all", g.meta.sources)}
          <button type="button" class="btn btn-sm" data-action="toggle-src" data-id="meta:all">${revealedSources.has("meta:all") ? "Masquer les sources" : "Afficher les sources"}</button>
        </div>`;
    }

    $("#view-more").innerHTML = `
      <h1 id="more-heading" class="view-title">Plus</h1>
      <div class="subtabs" role="tablist" aria-label="Sections complémentaires">
        ${tabs.map(([k, lbl]) => `
          <button type="button" class="btn btn-sm" role="tab" aria-selected="${state.more_subtab === k}" aria-pressed="${state.more_subtab === k}" data-action="set-more" data-val="${k}">${lbl}</button>`).join("")}
      </div>
      ${body}
    `;
  }

  function renderSearchResults(q) {
    const g = gameData();
    const term = q.trim().toLowerCase();
    const out = $("#search-results");
    if (!term) {
      out.innerHTML = `<p class="muted">Tape un mot-clé pour chercher dans les zones, trophées et l'histoire.</p>`;
      return;
    }
    const hits = [];
    g.zones.forEach((z) => {
      z.items.forEach((it) => {
        if (`${it.safe_title} ${it.hint} ${it.section}`.toLowerCase().includes(term)) {
          hits.push({ kind: "Guide", label: `${z.safe_label} — ${it.safe_title}`, tab: "guide", zone: z.id });
        }
      });
    });
    g.trophies.forEach((t) => {
      if (`${t.safe_label} ${t.description_safe} ${t.category}`.toLowerCase().includes(term)) {
        hits.push({ kind: "Trophée", label: t.safe_label, tab: "trophies" });
      }
    });
    g.lore.entries.forEach((e) => {
      if (`${e.safe_label}`.toLowerCase().includes(term)) {
        hits.push({ kind: "Histoire", label: e.safe_label, tab: "lore" });
      }
    });
    out.innerHTML = hits.length
      ? hits.slice(0, 25).map((h) => `
          <button type="button" class="btn btn-sm" style="justify-content:flex-start;text-align:left"
                  data-action="search-jump" data-tab="${h.tab}" data-zone="${esc(h.zone || "")}">
            <span class="badge">${h.kind}</span> ${esc(h.label)}
          </button>`).join("")
      : `<p class="muted">Aucun résultat (la recherche n'affiche que les libellés sans spoil).</p>`;
  }

  function render() {
    renderHeader();
    if (state.tab === "guide") renderGuide();
    else if (state.tab === "map") renderMap();
    else if (state.tab === "trophies") renderTrophies();
    else if (state.tab === "build") renderBuild();
    else renderMore();
  }

  // Événements globaux délégués
  document.addEventListener("click", async (e) => {
    const el = e.target.closest("[data-action]");
    if (!el) return;
    const { action, id, val, url, label, zone, floor, num, tab, key } = el.dataset;

    switch (action) {
      case "toggle-item":
        pushUndo();
        state.checked_items = safeSet(state.checked_items, id, !has(state.checked_items, id));
        saveState(); render(); break;
      case "toggle-item-in-pin":
        pushUndo();
        state.checked_items = safeSet(state.checked_items, id, !has(state.checked_items, id));
        saveState(); render(); openPinDialog(zone, Number(floor), Number(num)); break;
      case "reveal-pin-name": {
        const map = gameData().maps[zone];
        const p = map?.floors?.[Number(floor)]?.pins?.find((x) => x.num === Number(num));
        if (p?.related_item_id) {
          const cur = itemLevels.get(p.related_item_id) || 0;
          itemLevels.set(p.related_item_id, cur >= 2 ? 0 : 2);
          openPinDialog(zone, Number(floor), Number(num));
        }
        break;
      }
      case "toggle-src-in-pin":
        if (revealedSources.has(key)) revealedSources.delete(key); else revealedSources.add(key);
        openPinDialog(zone, Number(floor), Number(num)); break;
      case "cycle-item": {
        const next = ((itemLevels.get(id) || 0) + 1) % 4;
        if (next === 0) itemLevels.delete(id); else itemLevels.set(id, next);
        render(); break;
      }
      case "toggle-src":
        if (revealedSources.has(id)) revealedSources.delete(id); else revealedSources.add(id);
        render(); break;
      case "open-url":
        openSourceWarning(url, label); break;
      case "set-cycle":
        pushUndo(); state.cycle = Number(val); saveState(); render(); break;
      case "toggle-visited":
        pushUndo();
        state.visited_zones = safeSet(state.visited_zones, id, !has(state.visited_zones, id));
        saveState(); render(); break;
      case "toggle-zone-name":
        if (revealedZones.has(id)) revealedZones.delete(id); else revealedZones.add(id);
        render(); break;
      case "toggle-filter":
        if (val === "missable") state.filter_missable = !state.filter_missable;
        else state.filter_remaining = !state.filter_remaining;
        saveState(); render(); break;
      case "goto-map":
        state.tab = "map"; state.floor_idx = 0; mapZoom = 1; mapPanX = 0; mapPanY = 0;
        saveState(); render(); break;
      case "set-floor":
        state.floor_idx = Number(val); mapZoom = 1; mapPanX = 0; mapPanY = 0; saveState(); render(); break;
      case "toggle-map-filter":
        state.map_filters[val] = !state.map_filters[val]; saveState(); render(); break;
      case "toggle-map-text":
        state.map_text_mode = !state.map_text_mode; saveState(); render(); break;
      case "map-zoom":
        if (val === "in") mapZoom = Math.min(3.5, mapZoom + 0.35);
        else if (val === "out") mapZoom = Math.max(0.8, mapZoom - 0.35);
        else { mapZoom = 1; mapPanX = 0; mapPanY = 0; }
        render(); break;
      case "open-pin":
        openPinDialog(zone, Number(floor), Number(num)); break;
      case "toggle-trophy":
        pushUndo();
        state.obtained_trophies = safeSet(state.obtained_trophies, id, !has(state.obtained_trophies, id));
        saveState(); render(); break;
      case "toggle-trophy-rev":
        if (revealedTrophies.has(id)) revealedTrophies.delete(id); else revealedTrophies.add(id);
        render(); break;
      case "toggle-trophy-missable":
        state.trophy_missable = !state.trophy_missable; saveState(); render(); break;
      case "set-meta":
        state.online_meta = val === "online"; saveState(); render(); break;
      case "toggle-style":
        pushUndo();
        state.preferred_styles = safeSet(state.preferred_styles, val, !state.preferred_styles.includes(val));
        saveState(); render(); break;
      case "toggle-build-gear":
        revealedBuildGear = !revealedBuildGear; render(); break;
      case "set-more":
        state.more_subtab = val; saveState(); render(); break;
      case "toggle-bs":
        if (revealedBossSouls.has(id)) revealedBossSouls.delete(id); else revealedBossSouls.add(id);
        render(); break;
      case "toggle-ng":
        pushUndo();
        state.ng_checklist = safeSet(state.ng_checklist, id, !has(state.ng_checklist, id));
        saveState(); render(); break;
      case "toggle-lore":
        pushUndo();
        state.seen_lore_ids = safeSet(state.seen_lore_ids, id, !has(state.seen_lore_ids, id));
        saveState(); render(); break;
      case "toggle-lore-detail":
        state.lore_detail = !state.lore_detail; saveState(); render(); break;
      case "set-console":
        pushUndo(); state.console = val; saveState(); render(); break;
      case "save-hours": {
        const h = parseFloat($("#inp-hours").value);
        if (!Number.isNaN(h) && h >= 0) { pushUndo(); state.hours_played = h; saveState(); showToast("Heures enregistrées."); render(); }
        break;
      }
      case "set-scheme": {
        const meta = document.querySelector('meta[name="color-scheme"]');
        if (val === "system") { localStorage.removeItem("ds_web_color_scheme"); meta.content = "light dark"; }
        else { localStorage.setItem("ds_web_color_scheme", val); meta.content = val; }
        render(); break;
      }
      case "set-scale":
        localStorage.setItem("ds_web_font_scale", val);
        document.documentElement.style.setProperty("--font-scale", val);
        render(); break;
      case "toggle-img":
        if (revealedImages.has(id)) revealedImages.delete(id); else revealedImages.add(id);
        render();
        if ($("#dlg-pin").open) {
          const m = $("#dlg-pin-title").textContent.match(/#(\d+)/);
          if (m) openPinDialog(activeZoneId(), Math.min(state.floor_idx, gameData().maps[activeZoneId()].floors.length - 1), Number(m[1]));
        }
        break;
      case "lightbox":
        openLightbox(id, el.dataset.alt || ""); break;
      case "pick-img":
        pendingImageTargetId = id;
        $("#hidden-image-picker").click(); break;
      case "del-img":
        await deleteLocalImage(id);
        showToast("Capture locale supprimée.");
        render(); break;
      case "export-json": {
        const json = JSON.stringify(state, null, 2);
        const ta = $("#export-textarea");
        if (ta) ta.value = json;
        try {
          const blob = new Blob([json], { type: "application/json" });
          const a = document.createElement("a");
          a.href = URL.createObjectURL(blob);
          a.download = `dark-souls-guide-sauvegarde-${new Date().toISOString().slice(0, 10)}.json`;
          a.click();
          setTimeout(() => URL.revokeObjectURL(a.href), 1500);
        } catch (_) {}
        showToast("Sauvegarde exportée (fichier + texte).");
        break;
      }
      case "preview-import": {
        const raw = $("#export-textarea").value.trim();
        try {
          const parsed = JSON.parse(raw);
          if (typeof parsed !== "object" || !parsed) throw new Error("Objet JSON attendu");
          pendingImportState = { ...DEFAULT_STATE(), ...parsed };
          $("#dlg-import-summary").textContent =
            `Sauvegarde valide : ${(pendingImportState.obtained_trophies || []).length} trophée(s), ${(pendingImportState.checked_items || []).length} case(s) cochée(s), ${(pendingImportState.visited_zones || []).length} zone(s) visitée(s).`;
          $("#dlg-import").showModal();
        } catch (err) {
          showToast(`Import refusé : ${err.message}`);
        }
        break;
      }
      case "search-jump":
        $("#dlg-search").close();
        if (tab === "lore") { state.tab = "more"; state.more_subtab = "lore"; }
        else { state.tab = tab; if (zone) state.zone_by_game[state.game] = zone; }
        saveState(); render(); break;
    }
  });

  // Activation clavier des pins SVG (Enter / Space)
  document.addEventListener("keydown", (e) => {
    const pinEl = e.target.closest?.(".pin-btn");
    if (pinEl && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      openPinDialog(pinEl.dataset.zone, Number(pinEl.dataset.floor), Number(pinEl.dataset.num));
      return;
    }
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z" && !["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)) {
      e.preventDefault(); undo();
    } else if (!e.ctrlKey && !e.metaKey && e.key.toLowerCase() === "m" && !["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)) {
      hideAll();
    }
  });

  document.addEventListener("change", (e) => {
    const id = e.target.id;
    if (id === "zone-select" || id === "map-zone-select") {
      state.zone_by_game[state.game] = e.target.value;
      state.floor_idx = 0; mapZoom = 1; mapPanX = 0; mapPanY = 0;
      saveState(); render();
    } else if (id === "chk-show-locked") {
      state.map_show_locked = e.target.checked; saveState(); render();
    } else if (id === "chk-ps-plus") {
      pushUndo(); state.has_ps_plus = e.target.checked; saveState(); render();
    } else if (id === "chk-coop") {
      pushUndo(); state.has_coop_help = e.target.checked; saveState(); render();
    } else if (id === "chk-auto-unmask") {
      pushUndo(); state.auto_unmask = e.target.checked; saveState(); render();
    } else if (id === "chk-reduce-motion") {
      if (e.target.checked) { localStorage.setItem("ds_web_reduce_motion", "1"); document.documentElement.dataset.motion = "reduced"; }
      else { localStorage.removeItem("ds_web_reduce_motion"); delete document.documentElement.dataset.motion; }
    } else if (id === "hidden-image-picker" && e.target.files?.[0] && pendingImageTargetId) {
      const targetId = pendingImageTargetId;
      pendingImageTargetId = null;
      compressImageFile(e.target.files[0]).then(async (dataUrl) => {
        await saveLocalImage(targetId, dataUrl);
        revealedImages.delete(targetId); // floutée par défaut anti-spoil !
        showToast("Capture compressée et enregistrée localement (floutée par défaut).");
        render();
      }).catch((err) => showToast(`Erreur image : ${err.message}`));
      e.target.value = "";
    }
  });

  document.addEventListener("submit", (e) => {
    if (e.target.id === "build-form") {
      e.preventDefault();
      pushUndo();
      const fd = new FormData(e.target);
      const bi = state.build_input;
      ["level","vit","att","end","str_stat","dex","res","int_stat","fai"].forEach((k) => {
        const v = parseInt(fd.get(k), 10);
        if (!Number.isNaN(v)) bi[k] = Math.max(1, Math.min(999, v));
      });
      bi.weapon = String(fd.get("weapon") || "").trim();
      saveState();
      showToast("Conseils de build recalculés et sauvegardés.");
      render();
    }
  });

  // Navigation basse & barre haute
  document.querySelectorAll(".nav-btn").forEach((b) => {
    b.addEventListener("click", () => { state.tab = b.dataset.tab; saveState(); render(); window.scrollTo(0, 0); });
  });
  $("#game-select").addEventListener("change", (e) => {
    state.game = e.target.value; state.floor_idx = 0; mapZoom = 1; mapPanX = 0; mapPanY = 0;
    hideAll(); saveState(); render();
  });
  $("#btn-undo").addEventListener("click", undo);
  $("#btn-hide-all").addEventListener("click", hideAll);
  $("#btn-search-open").addEventListener("click", () => {
    $("#search-input").value = "";
    renderSearchResults("");
    $("#dlg-search").showModal();
  });
  $("#search-input").addEventListener("input", (e) => renderSearchResults(e.target.value));

  // Handlers de fermeture des dialogs natifs (reset returnValue obligatoire !)
  $("#dlg-source").addEventListener("close", (e) => {
    const dlg = e.currentTarget;
    if (dlg.returnValue === "open" && pendingSourceUrl) {
      window.open(pendingSourceUrl, "_blank", "noopener,noreferrer");
    }
    dlg.returnValue = "";
  });
  $("#dlg-import").addEventListener("close", (e) => {
    const dlg = e.currentTarget;
    if (dlg.returnValue === "confirm" && pendingImportState) {
      try { localStorage.setItem(BACKUP_KEY, JSON.stringify(state)); } catch (_) {}
      pushUndo();
      state = pendingImportState;
      saveState();
      showToast("Progression importée (copie de secours conservée localement).");
      render();
    }
    pendingImportState = null;
    dlg.returnValue = "";
  });
  ["dlg-pin", "dlg-search", "dlg-lightbox"].forEach((id) => {
    const d = document.getElementById(id);
    if (d) d.addEventListener("close", () => { d.returnValue = ""; });
  });

  // Synchro multi-onglets du thème
  window.addEventListener("storage", (e) => {
    if (e.key === "ds_web_color_scheme") {
      document.querySelector('meta[name="color-scheme"]').content = e.newValue || "light dark";
    }
  });

  // Manifest PWA & Service Worker uniquement en HTTPS ou localhost (zéro erreur CORS sur file://)
  if (location.protocol === "https:" || location.hostname === "localhost") {
    const ml = document.createElement("link");
    ml.rel = "manifest";
    ml.href = "./manifest.webmanifest";
    document.head.appendChild(ml);
    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("./sw.js").catch(() => {});
    }
  }

  // Initialisation
  installClosedByFallback();
  loadAllLocalImages().finally(render);
})();
