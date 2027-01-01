/* RJ Business Solutions — Blood Knowledge Base & Lang Brain OS Interactive Funnel */
(() => {
  "use strict";

  const REPO_URL = "https://github.com/rjbizsolution23-wq/blood-knowledge-base";
  const PAGES_URL = "https://rjbizsolution23-wq.github.io/blood-knowledge-base/";
  const API_URL = "https://api.github.com/repos/rjbizsolution23-wq/blood-knowledge-base";
  const STORAGE_KEY = "rj_blood_mastery_v1";

  const QUICKSTART = {
    clone: `git clone https://github.com/rjbizsolution23-wq/blood-knowledge-base.git
cd blood-knowledge-base
python scripts/bootstrap_repos.py        # Clones anomalyco/blood + builds FTS5 DB
python -m pytest tests/test_blood_brain.py -v
python brain_cli.py context-pack "zero-mock SQLite HTTP API"`,
    mcp: `{
  "mcpServers": {
    "blood-lang-brain": {
      "command": "python",
      "args": ["/path/to/blood-knowledge-base/mcp_brain_server.py"]
    }
  }
}`,
    wsl: `curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh && sh install.sh
export PATH="$HOME/.blood/bin:$PATH"
export BLOOD_DAEMON=1
sudo apt update && sudo apt install -y clang lld
cd blood_playground && blood load --stage-only . && blood test --engine vm`,
    prompt: `Set up Blood Knowledge Base from https://github.com/rjbizsolution23-wq/blood-knowledge-base
Read agent_skills/blood/SKILL.md and wire blood-lang-brain MCP (python install_global.py).
Use inner loop \`blood test\` and finish gate \`blood check && blood lint\`.`,
  };

  let kbData = null;
  let activeExp = "errors";
  let selectedStars = 0;
  const selectedAspects = new Set();

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function trackEvent(name, params = {}) {
    if (typeof window.fbq === "function") {
      window.fbq("trackCustom", name, params);
    }
  }

  function showToast(msg) {
    const t = $("#toast");
    t.textContent = msg;
    t.classList.add("show");
    clearTimeout(showToast._timer);
    showToast._timer = setTimeout(() => t.classList.remove("show"), 2600);
  }

  function esc(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function getShareUrl(source) {
    const u = new URL(PAGES_URL);
    u.searchParams.set("utm_source", source);
    u.searchParams.set("utm_medium", "social");
    u.searchParams.set("utm_campaign", "blood_kb_funnel");
    return u.toString();
  }

  // Live GitHub stats (falls back cleanly if offline or rate-limited)
  async function loadGitHubStats() {
    try {
      const res = await fetch(API_URL, { headers: { Accept: "application/vnd.github+json" } });
      if (!res.ok) return;
      const d = await res.json();
      $("#stat-stars").textContent = d.stargazers_count ?? 0;
      $("#stat-forks").textContent = d.forks_count ?? 0;
    } catch {
      $("#stat-stars").textContent = "Star";
      $("#stat-forks").textContent = "Fork";
    }
  }

  // Mastery persistence
  function getDoneSet() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      return new Set(raw ? JSON.parse(raw) : []);
    } catch {
      return new Set();
    }
  }

  function saveDoneSet(set) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(Array.from(set)));
    } catch {
      // Ignore storage quota errors
    }
  }

  function updateMasteryBadge() {
    const done = getDoneSet().size;
    const total = kbData?.mastery_modules?.length || 12;
    const pct = Math.round((done / total) * 100);
    $("#cnt-done").textContent = done;
    $("#mastery-pct").textContent = `${pct}% (${done}/${total})`;
    $("#mastery-fill").style.width = `${pct}%`;
  }

  // Quickstart tabs
  $$(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      $$(".tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      $("#quickstart-code").textContent = QUICKSTART[btn.dataset.tab] || QUICKSTART.clone;
    });
  });

  $("#copy-quickstart").addEventListener("click", async () => {
    const txt = $("#quickstart-code").textContent;
    try {
      await navigator.clipboard.writeText(txt);
      showToast("Command copied! Paste into your terminal.");
      trackEvent("BloodUseCopy", { tab: $(".tab-btn.active")?.dataset.tab || "clone" });
    } catch {
      showToast("Select & copy the code block manually.");
    }
  });

  // Interactive Blood Brain Explorer
  function renderExplorer() {
    const container = $("#explorer-results");
    const q = ($("#explorer-search").value || "").trim().toLowerCase();
    const isModules = activeExp === "modules";

    $("#explorer-search-row").classList.toggle("hidden", isModules);
    $("#mastery-progress-wrap").classList.toggle("hidden", !isModules);

    if (!kbData) {
      container.innerHTML = `<div class="result-item"><p class="result-body">Loading verified Blood Brain data&hellip;</p></div>`;
      return;
    }

    if (activeExp === "errors") {
      const list = kbData.error_codes.filter(
        (e) =>
          !q ||
          e.code.toLowerCase().includes(q) ||
          e.raised_when.toLowerCase().includes(q) ||
          e.fix.toLowerCase().includes(q)
      );
      $("#explorer-count").textContent = `${list.length} shown`;
      container.innerHTML = list.length
        ? list
            .map(
              (e) => `
          <div class="result-item">
            <div class="result-item-head">
              <span class="badge badge-gold"><code>${esc(e.code)}</code></span>
            </div>
            <p class="result-body"><strong>When:</strong> ${esc(e.raised_when)}<br/><strong>Fix:</strong> ${esc(e.fix)}</p>
          </div>`
            )
            .join("")
        : `<div class="result-item"><p class="result-body">No matching error codes.</p></div>`;
      return;
    }

    if (activeExp === "packages") {
      const list = kbData.packages.filter(
        (p) =>
          !q ||
          p.name.toLowerCase().includes(q) ||
          p.category.toLowerCase().includes(q) ||
          p.purpose.toLowerCase().includes(q)
      );
      $("#explorer-count").textContent = `${list.length} shown`;
      container.innerHTML = list.length
        ? list
            .map((p) => {
              const badges = [`<span class="badge badge-cyan">${esc(p.category)}</span>`];
              if (p.is_early) badges.push(`<span class="badge badge-gold">early</span>`);
              if (p.is_unaudited) badges.push(`<span class="badge badge-danger">UNAUDITED</span>`);
              return `
          <div class="result-item">
            <div class="result-item-head">
              <strong><code>${esc(p.name)}</code></strong> ${badges.join(" ")}
            </div>
            <p class="result-body">${esc(p.purpose)} &bull; <span class="muted">Authority: ${esc(p.authority)}</span></p>
          </div>`;
            })
            .join("")
        : `<div class="result-item"><p class="result-body">No matching packages.</p></div>`;
      return;
    }

    if (activeExp === "papers") {
      const list = kbData.papers.filter(
        (p) =>
          !q ||
          p.title.toLowerCase().includes(q) ||
          p.pillar.toLowerCase().includes(q) ||
          p.authors.toLowerCase().includes(q) ||
          p.venue.toLowerCase().includes(q)
      );
      $("#explorer-count").textContent = `${list.length} shown`;
      container.innerHTML = list.length
        ? list
            .map(
              (p) => `
          <div class="result-item">
            <div class="result-item-head">
              <span class="badge badge-gold">${esc(p.pillar)}</span>
              <span class="muted tiny">${esc(p.year)}</span>
            </div>
            <p class="result-body"><strong>${esc(p.title)}</strong><br/>${esc(p.authors)} &mdash; <em>${esc(p.venue)}</em>${p.doi ? ` &bull; DOI: <code>${esc(p.doi)}</code>` : ""}</p>
          </div>`
            )
            .join("")
        : `<div class="result-item"><p class="result-body">No matching papers.</p></div>`;
      return;
    }

    if (activeExp === "modules") {
      const doneSet = getDoneSet();
      updateMasteryBadge();
      container.innerHTML = kbData.mastery_modules
        .map((m) => {
          const checked = doneSet.has(m.module_num) ? "checked" : "";
          return `
        <label class="result-item module-item">
          <input type="checkbox" data-mod="${m.module_num}" ${checked} />
          <div>
            <div class="result-item-head">
              <span class="badge badge-gold">Week ${m.week} &bull; Module ${m.module_num}</span>
            </div>
            <p class="result-body"><strong>${esc(m.title)}</strong></p>
          </div>
        </label>`;
        })
        .join("");

      container.querySelectorAll('input[type="checkbox"]').forEach((cb) => {
        cb.addEventListener("change", () => {
          const set = getDoneSet();
          const num = Number(cb.dataset.mod);
          if (cb.checked) set.add(num);
          else set.delete(num);
          saveDoneSet(set);
          updateMasteryBadge();
          trackEvent("BloodMasteryToggle", { module: num, checked: cb.checked });
        });
      });
    }
  }

  $$(".exp-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      $$(".exp-tab").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      activeExp = btn.dataset.exp;
      renderExplorer();
    });
  });

  $("#explorer-search").addEventListener("input", renderExplorer);

  // 5-Star Rating & Review Composer
  const LABELS = {
    1: "1/5 — Needs work (tell us what to fix!)",
    2: "2/5 — Helpful start, room to grow",
    3: "3/5 — Solid reference",
    4: "4/5 — Very helpful for building with Blood",
    5: "5/5 — Essential Blood & AI agent vault!",
  };

  $$(".star-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      selectedStars = Number(btn.dataset.star);
      $$(".star-btn").forEach((b) => b.classList.toggle("active", Number(b.dataset.star) <= selectedStars));
      $("#rating-label").textContent = LABELS[selectedStars];
    });
  });

  $$(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      const a = chip.dataset.aspect;
      if (selectedAspects.has(a)) {
        selectedAspects.delete(a);
        chip.classList.remove("active");
      } else {
        selectedAspects.add(a);
        chip.classList.add("active");
      }
    });
  });

  $("#btn-post-review").addEventListener("click", () => {
    const stars = selectedStars || 5;
    const handle = ($("#review-handle").value || "").trim() || "Community Builder";
    const text = ($("#review-text").value || "").trim() || "Tried the Blood Knowledge Base & Lang Brain OS!";
    const aspects = Array.from(selectedAspects).join(", ") || "General";
    const title = `[Review] ${stars}/5 Stars — ${handle}`;
    const body = `**Rating:** ${"★".repeat(stars)}${"☆".repeat(5 - stars)} (${stars}/5)\n**Highlights:** ${aspects}\n**Reviewer:** ${handle}\n\n${text}\n\n---\n_Submitted from the [Blood Knowledge Base Funnel](${PAGES_URL})_`;
    const url = `${REPO_URL}/discussions/new?category=general&title=${encodeURIComponent(title)}&body=${encodeURIComponent(body)}`;
    trackEvent("BloodRateSubmit", { stars });
    window.open(url, "_blank", "noopener");
    showToast("Opening GitHub Discussions with your review!");
  });

  // Social Sharers (with UTM parameters)
  $("#share-fb").addEventListener("click", () => {
    const u = getShareUrl("facebook");
    trackEvent("BloodShareClick", { network: "facebook" });
    window.open(`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(u)}`, "_blank", "noopener,width=640,height=520");
  });

  $("#share-x").addEventListener("click", () => {
    const u = getShareUrl("x");
    const txt = "Check out the free, compiler-verified Blood (v0.0.25) Knowledge Base + 8-Tool MCP Brain + 15 CS Papers by @RickJefferson / RJ Business Solutions:";
    trackEvent("BloodShareClick", { network: "x" });
    window.open(`https://twitter.com/intent/tweet?text=${encodeURIComponent(txt)}&url=${encodeURIComponent(u)}`, "_blank", "noopener,width=640,height=420");
  });

  $("#share-li").addEventListener("click", () => {
    const u = getShareUrl("linkedin");
    trackEvent("BloodShareClick", { network: "linkedin" });
    window.open(`https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(u)}`, "_blank", "noopener,width=640,height=520");
  });

  $("#share-copy").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(getShareUrl("copy_link"));
      showToast("Share link copied with UTM tags!");
      trackEvent("BloodShareClick", { network: "copy" });
    } catch {
      showToast(PAGES_URL);
    }
  });

  $$(".collab-card").forEach((c) => {
    c.addEventListener("click", () => trackEvent("BloodCollabClick", { card: c.dataset.collab }));
  });

  // Load verified data.json
  async function initData() {
    try {
      const res = await fetch("data.json");
      kbData = await res.json();
      $("#stat-errors").textContent = kbData.counts.error_codes;
      $("#stat-packages").textContent = kbData.counts.packages;
      $("#stat-papers").textContent = kbData.counts.papers;
      $("#cnt-errors").textContent = kbData.counts.error_codes;
      $("#cnt-packages").textContent = kbData.counts.packages;
      $("#cnt-papers").textContent = kbData.counts.papers;
      updateMasteryBadge();
      renderExplorer();
    } catch {
      $("#explorer-results").innerHTML = `<div class="result-item"><p class="result-body">Could not load <code>data.json</code>. Serve via HTTP or visit <a href="${REPO_URL}">the GitHub repo</a>.</p></div>`;
    }
  }

  loadGitHubStats();
  initData();
})();
