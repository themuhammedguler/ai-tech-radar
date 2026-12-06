/* AI Kavramlar Bilgi Bankası & Teknoloji Radarı — Portal App (v6.0) */
(() => {
  const LEARNED_KEY = "ai_radar_learned_slugs_v1";
  const THEME_KEY = "ai_radar_theme_v1";
  const GITHUB_CONCEPTS_BASE = "https://github.com/themuhammedguler/ai-tech-radar/blob/main/concepts/";

  const state = {
    concepts: [],
    categories: [],
    queue: [],
    glossary: [],
    latestRadar: null,
    health: null,
    updatedAt: "-",
    activeTab: "concepts",
    selectedCategory: "Tümü",
    searchQuery: "",
    onlyUnlearned: false,
    learnedSlugs: new Set(),
    activeSlug: null,
    detailCache: new Map(),
    // Quiz state
    quizMode: "all",
    quizDeck: [],
    quizIndex: 0,
    quizRevealed: false,
    quizCorrect: 0,
    quizAnswered: 0
  };

  function loadLearned() {
    try {
      const raw = JSON.parse(localStorage.getItem(LEARNED_KEY) || "[]");
      if (Array.isArray(raw)) state.learnedSlugs = new Set(raw);
    } catch (_) {
      state.learnedSlugs = new Set();
    }
  }

  function saveLearned() {
    try {
      localStorage.setItem(LEARNED_KEY, JSON.stringify([...state.learnedSlugs]));
    } catch (_) {}
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function normalizeKey(str) {
    return String(str || "")
      .replace(/\([^)]*\)/g, "")
      .toLowerCase()
      .replace(/[ç]/g, "c")
      .replace(/[ğ]/g, "g")
      .replace(/[ı]/g, "i")
      .replace(/[ö]/g, "o")
      .replace(/[ş]/g, "s")
      .replace(/[ü]/g, "u")
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "");
  }

  function formatParagraphs(text) {
    return String(text || "")
      .split(/\n\s*\n/)
      .filter(Boolean)
      .map((p) => `<p>${escapeHtml(p.trim())}</p>`)
      .join("");
  }

  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY) || "dark";
    applyTheme(saved);
    document.getElementById("themeToggle").addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next);
      localStorage.setItem(THEME_KEY, next);
      if (state.activeSlug) {
        const c = state.detailCache.get(state.activeSlug) || state.concepts.find((x) => x.slug === state.activeSlug);
        if (c) renderMermaidInModal(c);
      }
      if (state.activeTab === "graph") renderKnowledgeGraph();
    });
  }

  function applyTheme(theme) {
    document.documentElement.dataset.theme = theme;
    const btn = document.getElementById("themeToggle");
    if (btn) btn.textContent = theme === "dark" ? "☀️" : "🌙";
    if (window.mermaid) {
      window.mermaid.initialize({
        startOnLoad: false,
        theme: theme === "dark" ? "dark" : "default",
        securityLevel: "strict"
      });
    }
  }

  function updateStats() {
    const total = state.concepts.length;
    const learnedCount = state.concepts.filter((c) => state.learnedSlugs.has(c.slug)).length;
    const pct = total > 0 ? Math.round((learnedCount / total) * 100) : 0;

    document.getElementById("statConcepts").textContent = total;
    document.getElementById("statGlossary").textContent = state.glossary.length;
    document.getElementById("statUptime").textContent =
      state.health && state.health.total_runs_recorded > 0
        ? `%${state.health.uptime_30d_pct}`
        : "%100";
    document.getElementById("statMastery").textContent = `${learnedCount} / ${total} (%${pct})`;
    document.getElementById("masteryBar").style.width = `${pct}%`;
    document.getElementById("footerUpdated").textContent = state.updatedAt || "-";
  }

  function renderCategoryPills() {
    const container = document.getElementById("categoryPills");
    const usedCats = new Set(state.concepts.map((c) => c.category));
    const cats = ["Tümü", ...state.categories.filter((c) => usedCats.has(c) || state.concepts.length === 0)];

    container.innerHTML = cats
      .map(
        (cat) =>
          `<button class="pill ${state.selectedCategory === cat ? "active" : ""}" data-cat="${escapeHtml(cat)}">${escapeHtml(cat)}</button>`
      )
      .join("");

    container.querySelectorAll(".pill").forEach((pill) => {
      pill.addEventListener("click", () => {
        state.selectedCategory = pill.dataset.cat;
        renderCategoryPills();
        renderConcepts();
      });
    });
  }

  function matchesSearch(haystack) {
    if (!state.searchQuery) return true;
    return haystack.toLowerCase().includes(state.searchQuery.toLowerCase());
  }

  // ------------------------------------------------------------------
  // Tab 1: Concepts Grid
  // ------------------------------------------------------------------
  function renderConcepts() {
    const grid = document.getElementById("conceptsGrid");
    const empty = document.getElementById("conceptsEmpty");

    const filtered = state.concepts.filter((c) => {
      if (state.selectedCategory !== "Tümü" && c.category !== state.selectedCategory) return false;
      if (state.onlyUnlearned && state.learnedSlugs.has(c.slug)) return false;
      const text = [
        c.title,
        c.short_name,
        c.one_liner,
        c.category,
        ...(c.aliases || []),
        ...(c.related_concepts || [])
      ].join(" ");
      return matchesSearch(text);
    });

    if (filtered.length === 0) {
      grid.innerHTML = "";
      empty.classList.remove("hidden");
      return;
    }

    empty.classList.add("hidden");
    grid.innerHTML = filtered
      .map((c) => {
        const isLearned = state.learnedSlugs.has(c.slug);
        const isMasterclass = Boolean(c.is_masterclass || (c.core_components || []).length > 0);
        const sourceLabel =
          c.source_type === "trend"
            ? "🔥 Trend Keşfi"
            : c.source_type === "custom"
              ? "✨ Özel İstek"
              : "🧭 Müfredat";
        return `
          <article class="concept-card ${isLearned ? "learned" : ""}" data-slug="${escapeHtml(c.slug)}" tabindex="0">
            <div class="card-top">
              <span class="badge badge-cat">${escapeHtml(c.category)}</span>
              <span class="badge badge-diff-${escapeHtml(c.difficulty)}">${escapeHtml(c.difficulty)}</span>
              ${isMasterclass ? '<span class="badge badge-masterclass">🎓 Masterclass</span>' : ""}
              ${isLearned ? '<span class="badge badge-learned">✅ Öğrendim</span>' : ""}
            </div>
            <h2>${escapeHtml(c.title)}</h2>
            <p>${escapeHtml(c.one_liner)}</p>
            <div class="card-footer">
              <span>${sourceLabel}</span>
              <span>${escapeHtml(c.created_date)}</span>
            </div>
          </article>
        `;
      })
      .join("");

    grid.querySelectorAll(".concept-card").forEach((card) => {
      const open = () => openConceptModal(card.dataset.slug);
      card.addEventListener("click", open);
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          open();
        }
      });
    });
  }

  // ------------------------------------------------------------------
  // Tab 2: Daily 25-Trend Radar
  // ------------------------------------------------------------------
  function renderRadarTab() {
    const container = document.getElementById("radarContainer");
    const r = state.latestRadar;
    if (!r || !r.date) {
      container.innerHTML = `
        <div class="empty-state">
          <h3>Günlük Radar verisi henüz senkronize edilmedi</h3>
          <p>Bir sonraki <code>full_daily</code> koşusu tamamlandığında günün 25 trendi ve AI Yönetici Özeti burada görünecek.</p>
        </div>`;
      return;
    }

    const b = r.briefing;
    const briefingHtml = b
      ? `
        <section class="radar-card">
          <h2>🧠 Günün Yapay Zeka Özeti (${escapeHtml(r.date)} · ${r.total_trends || 0} Trend)</h2>
          <div class="briefing-list">
            <div class="briefing-item"><strong>🌐 Sektör &amp; Büyük Olaylar:</strong> ${escapeHtml(b.sector_events)}</div>
            <div class="briefing-item"><strong>🛠️ Yazılım &amp; Açık Kaynak:</strong> ${escapeHtml(b.software_opensource)}</div>
            <div class="briefing-item"><strong>🔬 Yapay Zeka &amp; Araştırma:</strong> ${escapeHtml(b.ai_research)}</div>
          </div>
        </section>`
      : "";

    const spot = r.spotlight_concept;
    const spotHtml = spot
      ? `
        <section class="radar-spotlight" id="radarSpotlightCard">
          <div class="card-top" style="margin-bottom:8px;">
            <span class="badge badge-masterclass">🎓 Günün AI Kavramı</span>
            <span class="badge badge-cat">${escapeHtml(spot.category)}</span>
            <span class="badge badge-diff-${escapeHtml(spot.difficulty)}">${escapeHtml(spot.difficulty)}</span>
          </div>
          <h3 style="margin:0 0 6px;">${escapeHtml(spot.title)} →</h3>
          <p style="margin:0;color:var(--muted);font-size:0.92rem;">${escapeHtml(spot.one_liner)}</p>
        </section>`
      : "";

    const hnHtml = (r.hackernews || []).length
      ? `
        <section class="radar-card">
          <h3>🔥 HackerNews Günün Öne Çıkanları (${r.hackernews.length})</h3>
          <div class="radar-list">
            ${r.hackernews
              .map(
                (it, i) => `
                <div class="radar-row">
                  <div>
                    <div class="radar-row-title">${i + 1}. <a href="${escapeHtml(it.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(it.title)}</a></div>
                    <div class="radar-row-sub"><span class="badge">${escapeHtml(it.category)}</span></div>
                  </div>
                  <div class="radar-row-meta">
                    <span>⭐ ${it.points}</span>
                    <span>💬 ${it.comments}</span>
                    <a href="${escapeHtml(it.hn_url)}" target="_blank" rel="noopener noreferrer">HN ↗</a>
                  </div>
                </div>`
              )
              .join("")}
          </div>
        </section>`
      : "";

    const ghHtml = (r.github || []).length
      ? `
        <section class="radar-card">
          <h3>⭐ GitHub Trending Açık Kaynak Projeler (${r.github.length})</h3>
          <div class="radar-list">
            ${r.github
              .map(
                (g) => `
                <div class="radar-row">
                  <div>
                    <div class="radar-row-title"><a href="${escapeHtml(g.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(g.name)}</a></div>
                    <div class="radar-row-sub">${escapeHtml(g.description)}</div>
                  </div>
                  <div class="radar-row-meta">
                    <span class="badge badge-cat">${escapeHtml(g.language)}</span>
                    <span>⭐ ${Number(g.stars || 0).toLocaleString("tr-TR")}</span>
                    <span>🍴 ${Number(g.forks || 0).toLocaleString("tr-TR")}</span>
                  </div>
                </div>`
              )
              .join("")}
          </div>
        </section>`
      : "";

    const hfHtml = (r.huggingface || []).length
      ? `
        <section class="radar-card">
          <h3>🤗 Hugging Face Daily Papers (${r.huggingface.length})</h3>
          <div class="radar-list">
            ${r.huggingface
              .map(
                (p) => `
                <div class="radar-row">
                  <div>
                    <div class="radar-row-title"><a href="${escapeHtml(p.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(p.title)}</a></div>
                    <div class="radar-row-sub">${escapeHtml(p.summary)}</div>
                  </div>
                  <div class="radar-row-meta">
                    <span>🔺 ${p.upvotes}</span>
                    <span>💬 ${p.num_comments}</span>
                  </div>
                </div>`
              )
              .join("")}
          </div>
        </section>`
      : "";

    const axHtml = (r.arxiv || []).length
      ? `
        <section class="radar-card">
          <h3>🤖 ArXiv Güncel AI Araştırmaları (${r.arxiv.length})</h3>
          <div class="radar-list">
            ${r.arxiv
              .map(
                (p) => `
                <div class="radar-row">
                  <div>
                    <div class="radar-row-title"><a href="${escapeHtml(p.link)}" target="_blank" rel="noopener noreferrer">${escapeHtml(p.title)}</a></div>
                    <div class="radar-row-sub">${escapeHtml(p.summary)}</div>
                  </div>
                  <div class="radar-row-meta">
                    <span class="badge">${escapeHtml(p.category)}</span>
                    <span>📅 ${escapeHtml(p.published_date)}</span>
                  </div>
                </div>`
              )
              .join("")}
          </div>
        </section>`
      : "";

    container.innerHTML = `<div class="radar-panel">${briefingHtml}${spotHtml}${hnHtml}${ghHtml}${hfHtml}${axHtml}</div>`;

    const spotEl = document.getElementById("radarSpotlightCard");
    if (spotEl && spot) {
      spotEl.addEventListener("click", () => openConceptModal(spot.slug));
    }
  }

  // ------------------------------------------------------------------
  // Tab 3: Active Recall Quiz / Flashcard Engine
  // ------------------------------------------------------------------
  function buildQuizDeck(mode) {
    state.quizMode = mode;
    let pool = [];
    state.concepts.forEach((c) => {
      if (mode === "learned" && !state.learnedSlugs.has(c.slug)) return;
      (c.quiz || []).forEach((q) => {
        pool.push({
          slug: c.slug,
          conceptTitle: c.title,
          category: c.category,
          question: q.question,
          answer: q.answer
        });
      });
    });

    // Fisher-Yates shuffle
    for (let i = pool.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [pool[i], pool[j]] = [pool[j], pool[i]];
    }

    if (mode === "quick5") pool = pool.slice(0, 5);
    state.quizDeck = pool;
    state.quizIndex = 0;
    state.quizRevealed = false;
    state.quizCorrect = 0;
    state.quizAnswered = 0;
    renderQuizStage();
  }

  function renderQuizStage() {
    const stage = document.getElementById("quizStage");
    const scoreBadge = document.getElementById("quizScoreBadge");
    scoreBadge.textContent = `Skor: ${state.quizCorrect} / ${state.quizAnswered}`;

    if (state.quizDeck.length === 0) {
      stage.innerHTML = `
        <div class="empty-state">
          <h3>Bu filtre için henüz quiz sorusu yok</h3>
          <p>${state.quizMode === "learned" ? 'Önce birkaç kavramı "Öğrendim ✅" olarak işaretle veya "Tüm Sorular" modunu seç.' : "Bilgi bankasında rehberler biriktikçe sorular burada toplanır."}</p>
        </div>`;
      return;
    }

    if (state.quizIndex >= state.quizDeck.length) {
      const pct = state.quizAnswered > 0 ? Math.round((state.quizCorrect / state.quizAnswered) * 100) : 0;
      stage.innerHTML = `
        <div class="flashcard" style="text-align:center;">
          <h2>🎉 Tekrar Oturumu Tamamlandı!</h2>
          <p style="font-size:1.1rem;margin:12px 0 22px;">Sonucun: <strong>${state.quizCorrect} / ${state.quizAnswered} (%${pct})</strong></p>
          <button id="restartQuizBtn" class="btn btn-primary" type="button">🔄 Soruları Karıştır ve Tekrar Başla</button>
        </div>`;
      document.getElementById("restartQuizBtn").addEventListener("click", () => buildQuizDeck(state.quizMode));
      return;
    }

    const item = state.quizDeck[state.quizIndex];
    stage.innerHTML = `
      <div class="flashcard">
        <div class="flashcard-meta">
          <div class="card-top">
            <span class="badge badge-cat">${escapeHtml(item.category)}</span>
            <button class="mini-btn" id="jumpFromQuizBtn" type="button">📘 ${escapeHtml(item.conceptTitle)}</button>
          </div>
          <span class="badge">Soru ${state.quizIndex + 1} / ${state.quizDeck.length}</span>
        </div>
        <p class="flashcard-q">${escapeHtml(item.question)}</p>
        ${
          state.quizRevealed
            ? `
            <div class="flashcard-a">
              <strong>💡 Cevap:</strong><br/>${escapeHtml(item.answer)}
            </div>
            <div class="flashcard-actions">
              <button id="markCorrectBtn" class="btn btn-success" type="button">✅ Bildim</button>
              <button id="markRepeatBtn" class="btn btn-warn" type="button">🔁 Tekrar Etmem Gerek</button>
            </div>`
            : `
            <div class="flashcard-actions">
              <button id="revealAnswerBtn" class="btn btn-primary" type="button">👁️ Cevabı Göster</button>
            </div>`
        }
      </div>`;

    document.getElementById("jumpFromQuizBtn").addEventListener("click", () => openConceptModal(item.slug));

    if (!state.quizRevealed) {
      document.getElementById("revealAnswerBtn").addEventListener("click", () => {
        state.quizRevealed = true;
        renderQuizStage();
      });
    } else {
      document.getElementById("markCorrectBtn").addEventListener("click", () => {
        state.quizCorrect += 1;
        state.quizAnswered += 1;
        state.quizIndex += 1;
        state.quizRevealed = false;
        renderQuizStage();
      });
      document.getElementById("markRepeatBtn").addEventListener("click", () => {
        state.quizAnswered += 1;
        state.quizIndex += 1;
        state.quizRevealed = false;
        renderQuizStage();
      });
    }
  }

  // ------------------------------------------------------------------
  // Tab 4: Interactive Pure-SVG Knowledge Graph
  // ------------------------------------------------------------------
  function renderKnowledgeGraph() {
    const wrap = document.getElementById("graphContainer");
    if (state.concepts.length === 0) {
      wrap.innerHTML = `<div class="empty-state"><h3>Kavram haritası için en az 1 rehber gerekli</h3></div>`;
      return;
    }

    const nodesMap = new Map();
    const edges = [];

    // Add covered concepts as primary nodes
    state.concepts.forEach((c) => {
      nodesMap.set(c.slug, {
        id: c.slug,
        label: c.short_name || c.title,
        fullTitle: c.title,
        status: state.learnedSlugs.has(c.slug) ? "learned" : "available",
        slug: c.slug,
        degree: 0
      });
    });

    // Add edges & related queued nodes
    state.concepts.forEach((c) => {
      (c.related_concepts || []).forEach((rel) => {
        const matched = findConceptByRelatedName(rel);
        const targetId = matched ? matched.slug : `q:${normalizeKey(rel)}`;
        if (!nodesMap.has(targetId)) {
          nodesMap.set(targetId, {
            id: targetId,
            label: rel.length > 24 ? rel.slice(0, 22) + "…" : rel,
            fullTitle: rel,
            status: "queued",
            slug: null,
            degree: 0
          });
        }
        if (c.slug !== targetId) {
          edges.push({ from: c.slug, to: targetId });
          nodesMap.get(c.slug).degree += 1;
          nodesMap.get(targetId).degree += 1;
        }
      });
    });

    const nodes = [...nodesMap.values()];
    const primaryNodes = nodes.filter((n) => n.status !== "queued");
    const queuedNodes = nodes.filter((n) => n.status === "queued");

    const width = 920;
    const height = Math.max(480, Math.min(720, 320 + nodes.length * 16));
    const cx = width / 2;
    const cy = height / 2;

    // Position primary nodes on inner ring (or center if 1) and queued nodes on outer ring
    primaryNodes.forEach((n, idx) => {
      if (primaryNodes.length === 1) {
        n.x = cx;
        n.y = cy;
      } else {
        const r = Math.min(width, height) * 0.22;
        const angle = (idx / primaryNodes.length) * Math.PI * 2 - Math.PI / 2;
        n.x = cx + Math.cos(angle) * r;
        n.y = cy + Math.sin(angle) * r;
      }
    });

    queuedNodes.forEach((n, idx) => {
      const r = Math.min(width, height) * 0.41;
      const angle = (idx / Math.max(1, queuedNodes.length)) * Math.PI * 2 - Math.PI / 3;
      n.x = cx + Math.cos(angle) * r;
      n.y = cy + Math.sin(angle) * r;
    });

    const isDark = document.documentElement.dataset.theme === "dark";
    const textColor = isDark ? "#e6edf7" : "#111827";
    const mutedColor = isDark ? "#93a4be" : "#52607a";
    const surfaceBg = isDark ? "#1a2234" : "#eef2f9";

    const edgeSvg = edges
      .map((e, idx) => {
        const a = nodesMap.get(e.from);
        const b = nodesMap.get(e.to);
        return `<line class="graph-edge" data-idx="${idx}" data-from="${escapeHtml(e.from)}" data-to="${escapeHtml(e.to)}" x1="${a.x.toFixed(1)}" y1="${a.y.toFixed(1)}" x2="${b.x.toFixed(1)}" y2="${b.y.toFixed(1)}" />`;
      })
      .join("");

    const nodeSvg = nodes
      .map((n) => {
        const radius = n.status === "queued" ? 16 : 24;
        const fill = n.status === "learned" ? "#10b981" : n.status === "available" ? "#6366f1" : surfaceBg;
        const stroke = n.status === "queued" ? mutedColor : fill;
        const dash = n.status === "queued" ? 'stroke-dasharray="4 3"' : "";
        return `
          <g class="graph-node" data-id="${escapeHtml(n.id)}" data-slug="${escapeHtml(n.slug || "")}" transform="translate(${n.x.toFixed(1)}, ${n.y.toFixed(1)})">
            <title>${escapeHtml(n.fullTitle)}${n.slug ? " (Açmak için tıkla)" : " (Öğrenme kuyruğunda)"}</title>
            <circle r="${radius}" fill="${fill}" stroke="${stroke}" stroke-width="2.2" ${dash} />
            <text y="${radius + 16}" text-anchor="middle" fill="${n.status === "queued" ? mutedColor : textColor}" font-size="${n.status === "queued" ? "11.5" : "12.5"}" font-weight="${n.status === "queued" ? "500" : "700"}">${escapeHtml(n.label)}</text>
          </g>`;
      })
      .join("");

    wrap.innerHTML = `<svg viewBox="0 0 ${width} ${height}" width="100%" style="max-width:${width}px;height:auto;">${edgeSvg}${nodeSvg}</svg>`;

    const nodeEls = wrap.querySelectorAll(".graph-node");
    const edgeEls = wrap.querySelectorAll(".graph-edge");

    nodeEls.forEach((el) => {
      const nid = el.dataset.id;
      el.addEventListener("mouseenter", () => {
        const neighbors = new Set([nid]);
        edgeEls.forEach((edgeEl) => {
          const hit = edgeEl.dataset.from === nid || edgeEl.dataset.to === nid;
          edgeEl.classList.toggle("highlighted", hit);
          edgeEl.classList.toggle("dimmed", !hit);
          if (hit) {
            neighbors.add(edgeEl.dataset.from);
            neighbors.add(edgeEl.dataset.to);
          }
        });
        nodeEls.forEach((nEl) => nEl.classList.toggle("dimmed", !neighbors.has(nEl.dataset.id)));
      });
      el.addEventListener("mouseleave", () => {
        edgeEls.forEach((e) => e.classList.remove("highlighted", "dimmed"));
        nodeEls.forEach((n) => n.classList.remove("dimmed"));
      });
      el.addEventListener("click", () => {
        if (el.dataset.slug) openConceptModal(el.dataset.slug);
      });
    });
  }

  // ------------------------------------------------------------------
  // Tab 5 & 6: Glossary & Queue
  // ------------------------------------------------------------------
  function renderGlossary() {
    const list = document.getElementById("glossaryList");
    const empty = document.getElementById("glossaryEmpty");

    const filtered = state.glossary.filter((t) =>
      matchesSearch([t.term, t.category, t.definition, t.example].join(" "))
    );

    if (filtered.length === 0) {
      list.innerHTML = "";
      empty.classList.remove("hidden");
      return;
    }

    empty.classList.add("hidden");
    list.innerHTML = filtered
      .map(
        (t) => `
        <article class="glossary-card">
          <div class="card-top">
            <span class="badge badge-cat">${escapeHtml(t.category)}</span>
            <span class="badge">${escapeHtml(t.date_str)}</span>
          </div>
          <h3>${escapeHtml(t.term)}</h3>
          <p>${escapeHtml(t.definition)}</p>
          ${t.example ? `<div class="glossary-example"><strong>Örnek:</strong> ${escapeHtml(t.example)}</div>` : ""}
        </article>`
      )
      .join("");
  }

  function renderQueue() {
    const container = document.getElementById("queueList");
    const filtered = state.queue.filter((q) => matchesSearch([q.topic, q.category].join(" ")));

    if (filtered.length === 0) {
      container.innerHTML = `<div class="empty-state"><h3>Kuyrukta eşleşen kavram yok</h3></div>`;
      return;
    }

    container.innerHTML = filtered
      .map(
        (q, idx) => `
        <div class="queue-item">
          <div><strong>#${idx + 1} · ${escapeHtml(q.topic)}</strong></div>
          <div class="card-top">
            <span class="badge badge-cat">${escapeHtml(q.category)}</span>
            <span class="badge ${q.priority === "high" ? "badge-diff-İleri" : ""}">
              ${q.priority === "high" ? "🔥 Öncelikli" : "⏳ Sırada"}
            </span>
          </div>
        </div>`
      )
      .join("");
  }

  // ------------------------------------------------------------------
  // Tab 7: System Health Dashboard
  // ------------------------------------------------------------------
  function renderHealthTab() {
    const container = document.getElementById("healthContainer");
    const h = state.health;
    if (!h || !(h.runs || []).length) {
      container.innerHTML = `
        <div class="empty-state">
          <h3>Henüz çalışma telemetrisi kaydedilmedi</h3>
          <p>İlk v6.0 koşusundan sonra 30 günlük uptime şeridi, kaynak bazlı sağlık durumu ve Gemini model gecikmeleri burada listelenecektir.</p>
        </div>`;
      return;
    }

    const latest = h.runs[0];
    const stripHtml = [...h.runs]
      .reverse()
      .map(
        (run) =>
          `<div class="health-bar ${escapeHtml(run.overall_status)}" title="${escapeHtml(run.date)} · ${escapeHtml(run.mode)} · ${escapeHtml(run.overall_status)} (${run.duration_sec}s)"></div>`
      )
      .join("");

    const sourceNames = {
      hackernews: "🔥 HackerNews",
      github: "⭐ GitHub Trending",
      huggingface: "🤗 Hugging Face",
      arxiv: "🤖 ArXiv",
      briefing: "🧠 Gemini Özet",
      concept_engine: "🎓 Kavram Motoru"
    };

    const sourcesHtml = Object.entries(latest.sources || {})
      .map(([k, v]) => {
        const cls = v.status === "SUCCESS" ? "badge-diff-Temel" : v.status === "DEGRADED" ? "badge-diff-Orta" : "badge-diff-İleri";
        return `
          <div class="source-pill-card">
            <div style="font-weight:600;font-size:0.88rem;margin-bottom:6px;">${sourceNames[k] || escapeHtml(k)}</div>
            <div class="card-top">
              <span class="badge ${cls}">${escapeHtml(v.status)}</span>
              <span class="badge">${v.count} öğe</span>
            </div>
          </div>`;
      })
      .join("");

    const historyRows = h.runs
      .slice(0, 12)
      .map(
        (run) => `
        <tr>
          <td><code>${escapeHtml(run.date)}</code></td>
          <td><code>${escapeHtml(run.mode)}</code></td>
          <td><span class="badge ${run.overall_status === "HEALTHY" ? "badge-diff-Temel" : run.overall_status === "DEGRADED" ? "badge-diff-Orta" : "badge-diff-İleri"}">${escapeHtml(run.overall_status)}</span></td>
          <td>${run.duration_sec}s</td>
          <td><code>${escapeHtml(run.gemini_model || "-")}</code></td>
          <td>${escapeHtml(run.note || "-")}</td>
        </tr>`
      )
      .join("");

    container.innerHTML = `
      <div class="radar-panel">
        <section class="radar-card">
          <div class="card-top">
            <h2 style="margin:0;">🩺 Sistem Sağlığı &amp; Uptime (%${h.uptime_30d_pct})</h2>
            <span class="badge">Son ${h.total_runs_recorded} koşu · Aktif Model: ${escapeHtml(latest.gemini_model || "-")}</span>
          </div>
          <div class="health-strip">${stripHtml}</div>
          <h3 style="margin-top:18px;">Son Koşu Kaynak Durumu (${escapeHtml(latest.date)} · ${latest.duration_sec}s)</h3>
          <div class="sources-grid">${sourcesHtml}</div>
        </section>
        <section class="radar-card">
          <h3>📋 Son Koşular Geçmişi</h3>
          <div style="overflow-x:auto;">
            <table class="comp-table">
              <thead>
                <tr><th>Tarih</th><th>Mod</th><th>Durum</th><th>Süre</th><th>Gemini Model</th><th>Not / Kavram</th></tr>
              </thead>
              <tbody>${historyRows}</tbody>
            </table>
          </div>
        </section>
      </div>`;
  }

  // ------------------------------------------------------------------
  // Masterclass Concept Reader Modal
  // ------------------------------------------------------------------
  function findConceptByRelatedName(name) {
    const targetKey = normalizeKey(name);
    return state.concepts.find((c) => {
      if (c.slug === targetKey || normalizeKey(c.title) === targetKey || normalizeKey(c.short_name) === targetKey) {
        return true;
      }
      return (c.aliases || []).some((a) => normalizeKey(a) === targetKey);
    });
  }

  async function renderMermaidInModal(concept) {
    const box = document.getElementById("mermaidContainer");
    if (!box || !concept.mermaid_diagram) return;
    if (!window.mermaid) {
      box.innerHTML = `<pre>${escapeHtml(concept.mermaid_diagram)}</pre>`;
      return;
    }
    try {
      const theme = document.documentElement.dataset.theme === "dark" ? "dark" : "default";
      window.mermaid.initialize({ startOnLoad: false, theme, securityLevel: "strict" });
      const id = `mmd_${Date.now()}`;
      const { svg } = await window.mermaid.render(id, concept.mermaid_diagram);
      box.innerHTML = svg;
    } catch (_) {
      box.innerHTML = `<pre>${escapeHtml(concept.mermaid_diagram)}</pre>`;
    }
  }

  function updateModalLearnedButton() {
    const btn = document.getElementById("toggleLearnedBtn");
    const isLearned = state.learnedSlugs.has(state.activeSlug);
    btn.classList.toggle("is-learned", isLearned);
    btn.textContent = isLearned ? "✅ Öğrendim" : "○ Öğrendim İşaretle";
  }

  async function loadConceptDetail(slug) {
    if (state.detailCache.has(slug)) return state.detailCache.get(slug);
    const summary = state.concepts.find((x) => x.slug === slug);
    if (!summary) return null;
    if (summary.technical_explanation) {
      state.detailCache.set(slug, summary);
      return summary;
    }
    const detailUrl = summary.detail_url || `data/concepts/${encodeURIComponent(slug)}.json`;
    const full = await safeFetchJson(detailUrl);
    const merged = full ? { ...summary, ...full } : summary;
    state.detailCache.set(slug, merged);
    return merged;
  }

  function renderMathInModal() {
    const bodyEl = document.getElementById("readerBody");
    if (!bodyEl || typeof window.renderMathInElement !== "function") return;
    try {
      window.renderMathInElement(bodyEl, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false },
          { left: "\\(", right: "\\)", display: false },
          { left: "\\[", right: "\\]", display: true }
        ],
        ignoredTags: ["script", "noscript", "style", "textarea", "pre", "code"],
        throwOnError: false
      });
    } catch (_) {}
  }

  async function openConceptModal(slug) {
    const summary = state.concepts.find((x) => x.slug === slug);
    if (!summary) return;
    state.activeSlug = slug;
    window.location.hash = `concept=${encodeURIComponent(slug)}`;

    const modal = document.getElementById("readerModal");
    modal.classList.remove("hidden");
    document.body.style.overflow = "hidden";
    document.getElementById("readerBody").innerHTML = `<div class="empty-state"><h3>📘 Rehber yükleniyor...</h3></div>`;

    const c = await loadConceptDetail(slug);
    if (!c || state.activeSlug !== slug) return;

    document.getElementById("readerMeta").innerHTML = `
      <span class="badge badge-cat">${escapeHtml(c.category)}</span>
      <span class="badge badge-diff-${escapeHtml(c.difficulty)}">${escapeHtml(c.difficulty)}</span>
      <span class="badge">📅 ${escapeHtml(c.created_date)}</span>
      ${(c.is_masterclass || (c.core_components || []).length) ? '<span class="badge badge-masterclass">🎓 Masterclass</span>' : ""}
    `;
    document.getElementById("rawGithubLink").href = `${GITHUB_CONCEPTS_BASE}${encodeURIComponent(c.slug)}.md`;
    updateModalLearnedButton();

    const componentsHtml = (c.core_components || []).length
      ? `
        <section class="reader-section">
          <h3>🧩 Temel Yapı Taşları (Core Components)</h3>
          <div class="components-grid">
            ${c.core_components
              .map(
                (comp) => `
                <div class="component-card">
                  <h4>🔹 ${escapeHtml(comp.name)}</h4>
                  <div class="component-role">${escapeHtml(comp.role)}</div>
                  <p class="component-detail">${escapeHtml(comp.detail)}</p>
                </div>`
              )
              .join("")}
          </div>
        </section>`
      : "";

    const flowHtml = (c.step_by_step_flow || []).length
      ? `
        <section class="reader-section">
          <h3>🔄 Adım Adım Çalışma Akışı</h3>
          <ol class="flow-list">
            ${c.step_by_step_flow
              .map((step) => `<li>${escapeHtml(step.replace(/^(?:Adım\s*\d+\s*:\s*|\d+[.)]\s*)/i, ""))}</li>`)
              .join("")}
          </ol>
        </section>`
      : "";

    const intuitionHtml = c.math_or_mechanics_intuition
      ? `
        <section class="reader-section">
          <h3>📐 Mekanik &amp; Matematiksel Sezgi</h3>
          <div class="intuition-box">${formatParagraphs(c.math_or_mechanics_intuition)}</div>
        </section>`
      : "";

    const comparisonHtml = (c.comparisons || []).length
      ? `
        <section class="reader-section">
          <h3>⚖️ Alternatiflerle Karşılaştırma</h3>
          <table class="comp-table">
            <thead>
              <tr><th>Alternatif</th><th>Temel Fark</th><th>Ne Zaman Hangisi Seçilmeli?</th></tr>
            </thead>
            <tbody>
              ${c.comparisons
                .map(
                  (r) => `
                  <tr>
                    <td><strong>${escapeHtml(r.alternative)}</strong></td>
                    <td>${escapeHtml(r.difference)}</td>
                    <td>${escapeHtml(r.when_to_choose)}</td>
                  </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </section>`
      : "";

    const mermaidHtml = c.mermaid_diagram
      ? `
        <section class="reader-section">
          <h3>🗺️ Mimari &amp; Akış Diyagramı</h3>
          <div id="mermaidContainer" class="mermaid-box">Diyagram çiziliyor...</div>
        </section>`
      : "";

    const codeHtml = c.how_to_code
      ? `
        <section class="reader-section">
          <h3>💻 Nasıl Yapılır? (Uygulamalı Kod Örneği)</h3>
          <div class="code-wrap">
            <div class="code-head">
              <span>${escapeHtml(c.how_to_code_lang || "python")}</span>
              <button id="copyCodeBtn" class="copy-btn" type="button">Kopyala</button>
            </div>
            <pre><code id="conceptCodeBlock">${escapeHtml(c.how_to_code)}</code></pre>
          </div>
          ${c.how_to_explanation ? formatParagraphs(c.how_to_explanation) : ""}
        </section>`
      : "";

    const usesHtml =
      (c.real_world_uses || []).length || (c.when_not_to_use || []).length
        ? `
        <section class="reader-section two-col">
          <div class="list-box">
            <h4>✅ Nerede Kullanılır?</h4>
            <ul>${(c.real_world_uses || []).map((u) => `<li>${escapeHtml(u)}</li>`).join("")}</ul>
          </div>
          <div class="list-box">
            <h4>⚠️ Ne Zaman Seçilmemeli?</h4>
            <ul>${(c.when_not_to_use || []).map((w) => `<li>${escapeHtml(w)}</li>`).join("")}</ul>
          </div>
        </section>`
        : "";

    const pitfallsHtml = (c.production_pitfalls || []).length
      ? `
        <section class="reader-section">
          <h3>🚨 Üretim Ortamı Tuzakları &amp; Çözümleri</h3>
          ${c.production_pitfalls
            .map(
              (p) => `
              <div class="pitfall-card">
                <div><strong>⚠️ Tuzak:</strong> ${escapeHtml(p.pitfall)}</div>
                <div class="pitfall-sol"><strong>✅ Çözüm:</strong> ${escapeHtml(p.solution)}</div>
              </div>`
            )
            .join("")}
        </section>`
      : "";

    const quizHtml = (c.quiz || []).length
      ? `
        <section class="reader-section">
          <h3>🧪 Kendini Test Et (Senaryo Soruları)</h3>
          ${c.quiz
            .map(
              (q, i) => `
              <div class="quiz-card">
                <div><strong>Soru ${i + 1}:</strong> ${escapeHtml(q.question)}</div>
                <details>
                  <summary>💡 Cevabı Gör</summary>
                  <div class="quiz-answer">${escapeHtml(q.answer)}</div>
                </details>
              </div>`
            )
            .join("")}
        </section>`
      : "";

    const readingHtml = (c.further_reading || []).length
      ? `
        <section class="reader-section">
          <h3>📚 Derinleşmek İçin Temel Kaynaklar</h3>
          ${c.further_reading
            .map(
              (r) => `
              <div class="reading-item">
                <span class="badge badge-cat">${escapeHtml(r.resource_type)}</span>
                <strong> ${escapeHtml(r.title)}</strong> — <span style="color:var(--muted);">${escapeHtml(r.why_read)}</span>
              </div>`
            )
            .join("")}
        </section>`
      : "";

    const relatedHtml = (c.related_concepts || []).length
      ? `
        <section class="reader-section">
          <h3>🔗 Sırada Ne Var? (Bağlantılı Kavramlar)</h3>
          <div class="related-chips">
            ${c.related_concepts
              .map((rel) => {
                const match = findConceptByRelatedName(rel);
                if (match && match.slug !== c.slug) {
                  return `<button class="related-chip clickable" data-jump="${escapeHtml(match.slug)}" type="button">📘 ${escapeHtml(rel)} →</button>`;
                }
                return `<span class="related-chip">⏳ ${escapeHtml(rel)} (Kuyrukta)</span>`;
              })
              .join("")}
          </div>
        </section>`
      : "";

    document.getElementById("readerBody").innerHTML = `
      <h2 id="readerTitle" class="reader-title">${escapeHtml(c.title)}</h2>
      <div class="callout-oneliner">💡 ${escapeHtml(c.one_liner)}</div>
      <section class="reader-section">
        <h3>🎯 Sezgisel Analoji (Hiç Bilmeyene)</h3>
        <div class="analogy-box">${formatParagraphs(c.analogy)}</div>
      </section>
      <section class="reader-section">
        <h3>⚙️ Derinlemesine Mühendislik Özeti</h3>
        ${formatParagraphs(c.technical_explanation)}
      </section>
      <section class="reader-section">
        <h3>🚀 Neden Önemli? Hangi Problemi Çözer?</h3>
        ${formatParagraphs(c.why_it_matters)}
      </section>
      ${componentsHtml}
      ${flowHtml}
      ${intuitionHtml}
      ${mermaidHtml}
      ${comparisonHtml}
      ${codeHtml}
      ${usesHtml}
      ${pitfallsHtml}
      ${quizHtml}
      ${readingHtml}
      ${relatedHtml}
    `;

    document.getElementById("readerBody").scrollTop = 0;

    const copyBtn = document.getElementById("copyCodeBtn");
    if (copyBtn) {
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(c.how_to_code || "");
          copyBtn.textContent = "Kopyalandı ✓";
          setTimeout(() => (copyBtn.textContent = "Kopyala"), 1500);
        } catch (_) {}
      });
    }

    document.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", () => openConceptModal(btn.dataset.jump));
    });

    renderMathInModal();
    renderMermaidInModal(c);
  }

  function closeModal() {
    document.getElementById("readerModal").classList.add("hidden");
    document.body.style.overflow = "";
    state.activeSlug = null;
    if (window.location.hash.startsWith("#concept=")) {
      history.replaceState(null, "", window.location.pathname + window.location.search);
    }
  }

  function bindExportImport() {
    document.getElementById("exportProgressBtn").addEventListener("click", () => {
      const payload = {
        exported_at: new Date().toISOString(),
        learned_slugs: [...state.learnedSlugs]
      };
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `ai-radar-progress-${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(url);
    });

    const fileInput = document.getElementById("importProgressFile");
    document.getElementById("importProgressBtn").addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", async (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      try {
        const data = JSON.parse(await file.text());
        const slugs = Array.isArray(data) ? data : data.learned_slugs;
        if (Array.isArray(slugs)) {
          state.learnedSlugs = new Set(slugs.map(String));
          saveLearned();
          updateStats();
          renderConcepts();
          if (state.activeTab === "graph") renderKnowledgeGraph();
          alert(`✅ ${state.learnedSlugs.size} öğrenilmiş kavram başarıyla geri yüklendi.`);
        }
      } catch (_) {
        alert("❌ Geçersiz JSON yedek dosyası.");
      } finally {
        fileInput.value = "";
      }
    });
  }

  function bindUIEvents() {
    const searchableTabs = new Set(["concepts", "glossary", "queue"]);
    document.querySelectorAll(".tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        state.activeTab = tab.dataset.tab;
        document.querySelectorAll(".tab").forEach((t) => {
          const isActive = t.dataset.tab === state.activeTab;
          t.classList.toggle("active", isActive);
          t.setAttribute("aria-selected", String(isActive));
        });
        document.querySelectorAll(".tab-panel").forEach((p) => {
          p.classList.toggle("active", p.id === `tab-${state.activeTab}`);
        });
        document.getElementById("controlsBar").classList.toggle("hidden", !searchableTabs.has(state.activeTab));
        document.getElementById("conceptsOnlyControls").classList.toggle("hidden", state.activeTab !== "concepts");

        if (state.activeTab === "quiz" && state.quizDeck.length === 0) buildQuizDeck(state.quizMode);
        if (state.activeTab === "graph") renderKnowledgeGraph();
      });
    });

    document.querySelectorAll(".quiz-mode-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".quiz-mode-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        buildQuizDeck(btn.dataset.qmode);
      });
    });

    document.getElementById("searchInput").addEventListener("input", (e) => {
      state.searchQuery = e.target.value.trim();
      renderConcepts();
      renderGlossary();
      renderQueue();
    });

    document.getElementById("onlyUnlearnedCheckbox").addEventListener("change", (e) => {
      state.onlyUnlearned = e.target.checked;
      renderConcepts();
    });

    document.getElementById("closeModalBtn").addEventListener("click", closeModal);
    document.getElementById("modalBackdrop").addEventListener("click", closeModal);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && state.activeSlug) closeModal();
    });

    document.getElementById("toggleLearnedBtn").addEventListener("click", () => {
      if (!state.activeSlug) return;
      if (state.learnedSlugs.has(state.activeSlug)) {
        state.learnedSlugs.delete(state.activeSlug);
      } else {
        state.learnedSlugs.add(state.activeSlug);
      }
      saveLearned();
      updateModalLearnedButton();
      updateStats();
      renderConcepts();
      if (state.activeTab === "graph") renderKnowledgeGraph();
    });

    bindExportImport();
  }

  async function safeFetchJson(path) {
    try {
      const resp = await fetch(path, { cache: "no-store" });
      if (resp.ok) return await resp.json();
    } catch (_) {}
    return null;
  }

  async function bootstrap() {
    loadLearned();
    initTheme();
    bindUIEvents();

    const [cData, gData, rData, hData] = await Promise.all([
      safeFetchJson("data/concepts.json"),
      safeFetchJson("data/glossary.json"),
      safeFetchJson("data/latest_radar.json"),
      safeFetchJson("data/health.json")
    ]);

    if (cData) {
      state.concepts = cData.concepts || [];
      state.categories = cData.categories || [];
      state.queue = cData.queue_preview || [];
      state.updatedAt = cData.updated_at || "-";
    }
    if (gData) state.glossary = gData.terms || [];
    if (rData) state.latestRadar = rData;
    if (hData) state.health = hData;

    updateStats();
    renderCategoryPills();
    renderConcepts();
    renderRadarTab();
    renderGlossary();
    renderQueue();
    renderHealthTab();

    if (window.location.hash.startsWith("#concept=")) {
      const slug = decodeURIComponent(window.location.hash.replace("#concept=", ""));
      if (slug) openConceptModal(slug);
    }
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
