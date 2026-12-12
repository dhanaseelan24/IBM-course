/**
 * dashboard.js
 * Application state controller: loads dashboard_data.json, coordinates filters, KPIs, charts, and explorer table.
 */
(function (global) {
  "use strict";

  const DATA_URLS = [
    "../backend/output/dashboard_data.json",
    "./assets/dashboard_data.json",
  ];

  const state = {
    rawPayload: null,
    allRecords: [],
    filteredRecords: [],
    searchedRecords: [],
    filters: {
      type: "ALL",
      releaseYear: "ALL",
      country: "ALL",
      rating: "ALL",
      genre: "ALL",
    },
    searchQuery: "",
    sortKey: "release_year",
    sortDirection: "desc",
    currentPage: 1,
    pageSize: 25,
  };

  function setStatusPill(text, mode) {
    const pill = document.getElementById("dataset-status-pill");
    if (!pill) return;
    pill.textContent = text;
    pill.className = `status-pill ${mode}`;
  }

  function showNotice(title, messageHtml) {
    const notice = document.getElementById("data-notice");
    const titleEl = document.getElementById("notice-title");
    const msgEl = document.getElementById("notice-message");
    if (titleEl && title) titleEl.textContent = title;
    if (msgEl && messageHtml) msgEl.innerHTML = messageHtml;
    if (notice) notice.classList.remove("hidden");
  }

  function hideNotice() {
    const notice = document.getElementById("data-notice");
    if (notice) notice.classList.add("hidden");
  }

  function formatNumber(val) {
    if (val === null || val === undefined || Number.isNaN(val)) return "--";
    return Number(val).toLocaleString();
  }

  function updateKPIs(kpis) {
    document.getElementById("kpi-total-titles").textContent = formatNumber(kpis.totalTitles);
    document.getElementById("kpi-total-movies").textContent = formatNumber(kpis.moviesCount);
    document.getElementById("kpi-movies-sub").textContent = `${kpis.moviesPct}% of selection`;
    document.getElementById("kpi-total-tv").textContent = formatNumber(kpis.tvShowsCount);
    document.getElementById("kpi-tv-sub").textContent = `${kpis.tvShowsPct}% of selection`;
    document.getElementById("kpi-countries").textContent = formatNumber(kpis.countriesCount);
    document.getElementById("kpi-genres").textContent = formatNumber(kpis.genresCount);
    document.getElementById("kpi-latest-year").textContent = kpis.latestReleaseYear ?? "--";

    const badge = document.getElementById("filtered-count-badge");
    if (badge) {
      badge.textContent = `${formatNumber(kpis.totalTitles)} titles matched`;
    }
  }

  function sortRecords(records) {
    const { sortKey, sortDirection } = state;
    const multiplier = sortDirection === "asc" ? 1 : -1;

    return [...records].sort((a, b) => {
      const valA = a[sortKey];
      const valB = b[sortKey];

      if (valA === null || valA === undefined) return 1;
      if (valB === null || valB === undefined) return -1;

      if (typeof valA === "number" && typeof valB === "number") {
        return (valA - valB) * multiplier;
      }
      return String(valA).localeCompare(String(valB)) * multiplier;
    });
  }

  function updateSortHeaders() {
    const headers = document.querySelectorAll("#catalog-table thead th.sortable");
    headers.forEach((th) => {
      const icon = th.querySelector(".sort-icon");
      if (!icon) return;
      if (th.dataset.sort === state.sortKey) {
        icon.textContent = state.sortDirection === "asc" ? "▲" : "▼";
      } else {
        icon.textContent = "";
      }
    });
  }

  function renderTable() {
    const tbody = document.getElementById("catalog-table-body");
    const paginationInfo = document.getElementById("pagination-info");
    const pageIndicator = document.getElementById("page-indicator");
    const prevBtn = document.getElementById("prev-page-btn");
    const nextBtn = document.getElementById("next-page-btn");

    const sorted = sortRecords(state.searchedRecords);
    const total = sorted.length;
    const totalPages = Math.max(1, Math.ceil(total / state.pageSize));
    if (state.currentPage > totalPages) state.currentPage = totalPages;

    const startIdx = (state.currentPage - 1) * state.pageSize;
    const endIdx = Math.min(startIdx + state.pageSize, total);
    const pageRows = sorted.slice(startIdx, endIdx);

    updateSortHeaders();

    if (pageRows.length === 0) {
      tbody.innerHTML = '<tr><td colspan="9" class="empty-cell">No catalog records match the current filters or search query.</td></tr>';
    } else {
      tbody.innerHTML = pageRows
        .map((row) => {
          const typeClass = row.type === "Movie" ? "movie" : "tv-show";
          const countriesText = Array.isArray(row.countries) && row.countries.length ? row.countries.join(", ") : "Unknown";
          const genresText = Array.isArray(row.genres) && row.genres.length ? row.genres.join(", ") : "Unknown";
          return `
            <tr>
              <td>${escapeHtml(row.show_id || "--")}</td>
              <td>${escapeHtml(row.title || "--")}</td>
              <td><span class="type-pill ${typeClass}">${escapeHtml(row.type || "--")}</span></td>
              <td>${escapeHtml(row.director || "Unknown")}</td>
              <td>${escapeHtml(countriesText)}</td>
              <td>${escapeHtml(row.release_year ?? "--")}</td>
              <td>${escapeHtml(row.rating || "Not Rated")}</td>
              <td>${escapeHtml(row.duration || "--")}</td>
              <td>${escapeHtml(genresText)}</td>
            </tr>
          `;
        })
        .join("");
    }

    const startDisplay = total === 0 ? 0 : startIdx + 1;
    paginationInfo.textContent = `Showing ${formatNumber(startDisplay)} to ${formatNumber(endIdx)} of ${formatNumber(total)} entries`;
    pageIndicator.textContent = `Page ${state.currentPage} of ${totalPages}`;
    prevBtn.disabled = state.currentPage <= 1;
    nextBtn.disabled = state.currentPage >= totalPages;
  }

  function escapeHtml(value) {
    return String(value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function refreshDashboard(recomputeCharts = true) {
    state.filteredRecords = global.NetflixFilters.applyFilters(state.allRecords, state.filters);
    state.searchedRecords = global.NetflixFilters.applySearch(state.filteredRecords, state.searchQuery);

    if (recomputeCharts) {
      const metrics = global.NetflixFilters.computeDashboardMetrics(state.filteredRecords);
      updateKPIs(metrics.kpis);
      global.NetflixCharts.renderAllCharts(metrics);
    }

    state.currentPage = 1;
    renderTable();
  }

  function loadPayload(payload) {
    if (!payload || !Array.isArray(payload.records)) {
      throw new Error("Invalid dashboard_data.json structure: missing 'records' array.");
    }

    state.rawPayload = payload;
    state.allRecords = payload.records;

    hideNotice();
    setStatusPill(`Live: ${formatNumber(state.allRecords.length)} Titles`, "status-ready");

    const tsEl = document.getElementById("footer-generated-at");
    if (tsEl && payload.metadata && payload.metadata.generated_at_utc) {
      tsEl.textContent = `Dataset generated: ${new Date(payload.metadata.generated_at_utc).toLocaleString()}`;
    }

    global.NetflixFilters.populateFilterControls(payload.filter_options || {});
    refreshDashboard(true);
  }

  async function fetchDashboardJson() {
    setStatusPill("Loading data...", "status-loading");
    let lastError = "Unknown error";
    for (const url of DATA_URLS) {
      try {
        const response = await fetch(url, { cache: "no-store" });
        if (!response.ok) {
          lastError = `HTTP ${response.status} at ${url}`;
          continue;
        }
        const payload = await response.json();
        loadPayload(payload);
        return;
      } catch (err) {
        lastError = err.message;
      }
    }

    setStatusPill("Dataset Not Loaded", "status-error");
    showNotice(
      "Connect Processed Dataset",
      `Could not load <code>dashboard_data.json</code> (${escapeHtml(lastError)}). Place <code>netflix_movies.csv</code> in <code>backend/data/</code>, run <code>python backend/src/export_data.py</code>, and serve over HTTP, or select <code>dashboard_data.json</code> manually.`
    );
  }

  function bindEvents() {
    const filterBindings = [
      ["filter-type", "type"],
      ["filter-year", "releaseYear"],
      ["filter-country", "country"],
      ["filter-rating", "rating"],
      ["filter-genre", "genre"],
    ];

    filterBindings.forEach(([elementId, stateKey]) => {
      const el = document.getElementById(elementId);
      if (!el) return;
      el.addEventListener("change", (event) => {
        state.filters[stateKey] = event.target.value;
        refreshDashboard(true);
      });
    });

    const resetBtn = document.getElementById("reset-filters-btn");
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        state.filters = { type: "ALL", releaseYear: "ALL", country: "ALL", rating: "ALL", genre: "ALL" };
        state.searchQuery = "";
        filterBindings.forEach(([elementId]) => {
          const el = document.getElementById(elementId);
          if (el) el.value = "ALL";
        });
        const searchInput = document.getElementById("table-search");
        if (searchInput) searchInput.value = "";
        refreshDashboard(true);
      });
    }

    // Debounced search
    const searchInput = document.getElementById("table-search");
    let searchTimer = null;
    if (searchInput) {
      searchInput.addEventListener("input", (event) => {
        clearTimeout(searchTimer);
        searchTimer = setTimeout(() => {
          state.searchQuery = event.target.value;
          state.searchedRecords = global.NetflixFilters.applySearch(state.filteredRecords, state.searchQuery);
          state.currentPage = 1;
          renderTable();
        }, 160);
      });
    }

    // Page size selector
    const pageSizeEl = document.getElementById("table-page-size");
    if (pageSizeEl) {
      pageSizeEl.addEventListener("change", (event) => {
        state.pageSize = Number(event.target.value) || 25;
        state.currentPage = 1;
        renderTable();
      });
    }

    // Sortable column headers
    document.querySelectorAll("#catalog-table thead th.sortable").forEach((th) => {
      th.addEventListener("click", () => {
        const key = th.dataset.sort;
        if (state.sortKey === key) {
          state.sortDirection = state.sortDirection === "asc" ? "desc" : "asc";
        } else {
          state.sortKey = key;
          state.sortDirection = key === "release_year" || key === "duration_value" ? "desc" : "asc";
        }
        state.currentPage = 1;
        renderTable();
      });
    });

    // Pagination buttons
    document.getElementById("prev-page-btn")?.addEventListener("click", () => {
      if (state.currentPage > 1) {
        state.currentPage -= 1;
        renderTable();
      }
    });

    document.getElementById("next-page-btn")?.addEventListener("click", () => {
      const totalPages = Math.max(1, Math.ceil(state.searchedRecords.length / state.pageSize));
      if (state.currentPage < totalPages) {
        state.currentPage += 1;
        renderTable();
      }
    });

    // Manual JSON upload fallback
    document.getElementById("json-file-input")?.addEventListener("change", (event) => {
      const file = event.target.files?.[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const parsed = JSON.parse(e.target.result);
          loadPayload(parsed);
        } catch (err) {
          setStatusPill("Invalid JSON", "status-error");
          showNotice("Invalid JSON File", `Could not parse uploaded file: ${escapeHtml(err.message)}`);
        }
      };
      reader.readAsText(file);
    });

    document.getElementById("retry-fetch-btn")?.addEventListener("click", fetchDashboardJson);

    // Nav link active highlight
    const navLinks = document.querySelectorAll(".main-nav .nav-link");
    navLinks.forEach((link) => {
      link.addEventListener("click", () => {
        navLinks.forEach((item) => item.classList.remove("active"));
        link.classList.add("active");
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    bindEvents();
    fetchDashboardJson();
  });
})(window);
