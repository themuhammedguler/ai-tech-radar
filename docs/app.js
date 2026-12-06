/* AI Kavramlar Bilgi Bankası — Interactive Portal App (v5.0) */
(() => {
  const LEARNED_KEY = "ai_radar_learned_slugs_v1";
  const THEME_KEY = "ai_radar_theme_v1";
  const GITHUB_CONCEPTS_BASE = "https://github.com/themuhammedguler/ai-tech-radar/blob/main/concepts/";

  const state = {
    concepts: [],
    categories: [],
    queue: [],
    glossary: [],
    updatedAt: "-",
    activeTab: "concepts",
    selectedCategory: "Tümü",
    searchQuery: "",
    onlyUnlearned: false,
    learnedSlugs: new Set(),
    activeSlug: null
  };

  function loadLearned() {
    try {
      const raw = JSON.parse(localStorage.getItem(LEARNED_KEY) || "[]");
      if (Array.isArray(raw)) {
        state.learnedSlugs = new Set(raw);
      }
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

  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY) || "dark";
    applyTheme(saved);
    document.getElementById("themeToggle").addEventListener("click", () => {
      const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next);
      localStorage.setItem(THEME_KEY, next);
      if (state.activeSlug) {
        const c = state.concepts.find((x) => x.slug === state.activeSlug);
        if (c) renderMermaidInModal(c);
      }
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
        securityLevel: "loose"
      });
    }
  }

  function updateStats() {
    const total = state.concepts.length;
    const learnedCount = state.concepts.filter((c) => state.learnedSlugs.has(c.slug)).length;
    const pct = total > 0 ? Math.round((learnedCount / total) * 100) : 0;

    document.getElementById("statConcepts").textContent = total;
    document.getElementById("statGlossary").textContent = state.glossary.length;
    document.getElementById("statQueue").textContent = state.queue.length;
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
        </article>
      `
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
          <div>
            <strong>#${idx + 1} · ${escapeHtml(q.topic)}</strong>
          </div>
          <div class="card-top">
            <span class="badge badge-cat">${escapeHtml(q.category)}</span>
            <span class="badge ${q.priority === "high" ? "badge-diff-İleri" : ""}">
              ${q.priority === "high" ? "🔥 Öncelikli" : "⏳ Sırada"}
            </span>
          </div>
        </div>
      `
      )
      .join("");
  }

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
      window.mermaid.initialize({ startOnLoad: false, theme, securityLevel: "loose" });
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

  function openConceptModal(slug) {
    const c = state.concepts.find((x) => x.slug === slug);
    if (!c) return;
    state.activeSlug = slug;
    window.location.hash = `concept=${encodeURIComponent(slug)}`;

    document.getElementById("readerMeta").innerHTML = `
      <span class="badge badge-cat">${escapeHtml(c.category)}</span>
      <span class="badge badge-diff-${escapeHtml(c.difficulty)}">${escapeHtml(c.difficulty)}</span>
      <span class="badge">📅 ${escapeHtml(c.created_date)}</span>
    `;
    document.getElementById("rawGithubLink").href = `${GITHUB_CONCEPTS_BASE}${encodeURIComponent(c.slug)}.md`;
    updateModalLearnedButton();

    const techParagraphs = String(c.technical_explanation || "")
      .split(/\n\s*\n/)
      .filter(Boolean)
      .map((p) => `<p>${escapeHtml(p)}</p>`)
      .join("");

    const comparisonHtml = (c.comparisons || []).length
      ? `
        <section class="reader-section">
          <h3>⚖️ Alternatiflerle Karşılaştırma</h3>
          <table class="comp-table">
            <thead>
              <tr>
                <th>Alternatif</th>
                <th>Temel Fark</th>
                <th>Ne Zaman Hangisi Seçilmeli?</th>
              </tr>
            </thead>
            <tbody>
              ${c.comparisons
                .map(
                  (r) => `
                  <tr>
                    <td><strong>${escapeHtml(r.alternative)}</strong></td>
                    <td>${escapeHtml(r.difference)}</td>
                    <td>${escapeHtml(r.when_to_choose)}</td>
                  </tr>
                `
                )
                .join("")}
            </tbody>
          </table>
        </section>
      `
      : "";

    const mermaidHtml = c.mermaid_diagram
      ? `
        <section class="reader-section">
          <h3>🗺️ Mimari &amp; Akış Diyagramı</h3>
          <div id="mermaidContainer" class="mermaid-box">Diyagram çiziliyor...</div>
        </section>
      `
      : "";

    const codeHtml = c.how_to_code
      ? `
        <section class="reader-section">
          <h3>💻 Nasıl Yapılır? (Pratik Örnek)</h3>
          <div class="code-wrap">
            <div class="code-head">
              <span>${escapeHtml(c.how_to_code_lang || "python")}</span>
              <button id="copyCodeBtn" class="copy-btn" type="button">Kopyala</button>
            </div>
            <pre><code id="conceptCodeBlock">${escapeHtml(c.how_to_code)}</code></pre>
          </div>
          ${c.how_to_explanation ? `<p>${escapeHtml(c.how_to_explanation)}</p>` : ""}
        </section>
      `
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
        </section>
      `
        : "";

    const quizHtml = (c.quiz || []).length
      ? `
        <section class="reader-section">
          <h3>🧪 Kendini Test Et</h3>
          ${c.quiz
            .map(
              (q, i) => `
              <div class="quiz-card">
                <div><strong>Soru ${i + 1}:</strong> ${escapeHtml(q.question)}</div>
                <details>
                  <summary>💡 Cevabı Gör</summary>
                  <div class="quiz-answer">${escapeHtml(q.answer)}</div>
                </details>
              </div>
            `
            )
            .join("")}
        </section>
      `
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
        </section>
      `
      : "";

    document.getElementById("readerBody").innerHTML = `
      <h2 id="readerTitle" class="reader-title">${escapeHtml(c.title)}</h2>
      <div class="callout-oneliner">💡 ${escapeHtml(c.one_liner)}</div>
      <section class="reader-section">
        <h3>🎯 Sezgisel Analoji (Hiç Bilmeyene)</h3>
        <div class="analogy-box"><p>${escapeHtml(c.analogy)}</p></div>
      </section>
      <section class="reader-section">
        <h3>⚙️ Nasıl Çalışır? (Mühendislik Özeti)</h3>
        ${techParagraphs}
      </section>
      <section class="reader-section">
        <h3>🚀 Neden Önemli? Hangi Problemi Çözer?</h3>
        <p>${escapeHtml(c.why_it_matters)}</p>
      </section>
      ${mermaidHtml}
      ${comparisonHtml}
      ${codeHtml}
      ${usesHtml}
      ${quizHtml}
      ${relatedHtml}
    `;

    const modal = document.getElementById("readerModal");
    modal.classList.remove("hidden");
    document.body.style.overflow = "hidden";
    document.getElementById("readerBody").scrollTop = 0;

    // Bind copy button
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

    // Bind related concept jump buttons
    document.querySelectorAll("[data-jump]").forEach((btn) => {
      btn.addEventListener("click", () => openConceptModal(btn.dataset.jump));
    });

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

  function bindUIEvents() {
    // Tabs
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
        document.getElementById("conceptsOnlyControls").classList.toggle("hidden", state.activeTab !== "concepts");
      });
    });

    // Search
    document.getElementById("searchInput").addEventListener("input", (e) => {
      state.searchQuery = e.target.value.trim();
      renderConcepts();
      renderGlossary();
      renderQueue();
    });

    // Unlearned toggle
    document.getElementById("onlyUnlearnedCheckbox").addEventListener("change", (e) => {
      state.onlyUnlearned = e.target.checked;
      renderConcepts();
    });

    // Modal controls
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
    });
  }

  async function bootstrap() {
    loadLearned();
    initTheme();
    bindUIEvents();

    try {
      const [cResp, gResp] = await Promise.all([
        fetch("data/concepts.json", { cache: "no-store" }),
        fetch("data/glossary.json", { cache: "no-store" })
      ]);

      if (cResp.ok) {
        const cData = await cResp.json();
        state.concepts = cData.concepts || [];
        state.categories = cData.categories || [];
        state.queue = cData.queue_preview || [];
        state.updatedAt = cData.updated_at || "-";
      }
      if (gResp.ok) {
        const gData = await gResp.json();
        state.glossary = gData.terms || [];
      }
    } catch (err) {
      console.error("Veri yüklenemedi:", err);
    }

    updateStats();
    renderCategoryPills();
    renderConcepts();
    renderGlossary();
    renderQueue();

    // Open direct hash link if present (#concept=energy-based-models)
    if (window.location.hash.startsWith("#concept=")) {
      const slug = decodeURIComponent(window.location.hash.replace("#concept=", ""));
      if (slug) openConceptModal(slug);
    }
  }

  document.addEventListener("DOMContentLoaded", bootstrap);
})();
