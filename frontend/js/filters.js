/**
 * filters.js
 * Handles filter dropdown population, record filtering, and live KPI/chart aggregations.
 */
(function (global) {
  "use strict";

  const MONTH_LABELS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
  ];

  function populateSelect(selectEl, values, defaultLabel) {
    if (!selectEl) return;
    selectEl.innerHTML = "";
    const defaultOpt = document.createElement("option");
    defaultOpt.value = "ALL";
    defaultOpt.textContent = defaultLabel;
    selectEl.appendChild(defaultOpt);

    values.forEach((val) => {
      const opt = document.createElement("option");
      opt.value = String(val);
      opt.textContent = String(val);
      selectEl.appendChild(opt);
    });
  }

  function populateFilterControls(filterOptions) {
    populateSelect(document.getElementById("filter-type"), filterOptions.types || [], "All Types");
    const yearsDesc = [...(filterOptions.release_years || [])].sort((a, b) => b - a);
    populateSelect(document.getElementById("filter-year"), yearsDesc, "All Years");
    populateSelect(document.getElementById("filter-country"), filterOptions.countries || [], "All Countries");
    populateSelect(document.getElementById("filter-rating"), filterOptions.ratings || [], "All Ratings");
    populateSelect(document.getElementById("filter-genre"), filterOptions.genres || [], "All Genres");
  }

  function applyFilters(records, filterState) {
    const { type, releaseYear, country, rating, genre } = filterState;
    return records.filter((rec) => {
      if (type !== "ALL" && rec.type !== type) return false;
      if (releaseYear !== "ALL" && String(rec.release_year) !== releaseYear) return false;
      if (rating !== "ALL" && rec.rating !== rating) return false;
      if (country !== "ALL" && (!Array.isArray(rec.countries) || !rec.countries.includes(country))) return false;
      if (genre !== "ALL" && (!Array.isArray(rec.genres) || !rec.genres.includes(genre))) return false;
      return true;
    });
  }

  function applySearch(records, searchQuery) {
    const q = (searchQuery || "").trim().toLowerCase();
    if (!q) return records;
    return records.filter((rec) => {
      const haystack = [
        rec.show_id,
        rec.title,
        rec.type,
        rec.director,
        rec.primary_country,
        Array.isArray(rec.countries) ? rec.countries.join(", ") : "",
        rec.release_year,
        rec.rating,
        rec.duration,
        Array.isArray(rec.genres) ? rec.genres.join(", ") : "",
      ]
        .filter((v) => v !== null && v !== undefined)
        .join(" ")
        .toLowerCase();
      return haystack.includes(q);
    });
  }

  function computeDashboardMetrics(records) {
    const totalTitles = records.length;
    let moviesCount = 0;
    let tvShowsCount = 0;
    let latestReleaseYear = null;

    const uniqueCountries = new Set();
    const uniqueGenres = new Set();

    const yearlyMap = new Map();
    const monthlyCounts = new Array(12).fill(0);
    const countryMap = new Map();
    const genreMap = new Map();
    const ratingMap = new Map();
    const movieDurations = [];
    const tvSeasonMap = new Map();

    for (const rec of records) {
      const isMovie = rec.type === "Movie";
      const isTV = rec.type === "TV Show";
      if (isMovie) moviesCount += 1;
      if (isTV) tvShowsCount += 1;

      if (typeof rec.release_year === "number") {
        if (latestReleaseYear === null || rec.release_year > latestReleaseYear) {
          latestReleaseYear = rec.release_year;
        }
      }

      if (typeof rec.content_year === "number") {
        if (!yearlyMap.has(rec.content_year)) {
          yearlyMap.set(rec.content_year, { total: 0, movies: 0, tvShows: 0 });
        }
        const entry = yearlyMap.get(rec.content_year);
        entry.total += 1;
        if (isMovie) entry.movies += 1;
        if (isTV) entry.tvShows += 1;
      }

      if (typeof rec.content_month === "number" && rec.content_month >= 1 && rec.content_month <= 12) {
        monthlyCounts[rec.content_month - 1] += 1;
      }

      if (Array.isArray(rec.countries)) {
        for (const c of rec.countries) {
          uniqueCountries.add(c);
          if (!countryMap.has(c)) {
            countryMap.set(c, { total: 0, movies: 0, tvShows: 0 });
          }
          const cEntry = countryMap.get(c);
          cEntry.total += 1;
          if (isMovie) cEntry.movies += 1;
          if (isTV) cEntry.tvShows += 1;
        }
      }

      if (Array.isArray(rec.genres)) {
        for (const g of rec.genres) {
          uniqueGenres.add(g);
          genreMap.set(g, (genreMap.get(g) || 0) + 1);
        }
      }

      const ratingKey = rec.rating || "Not Rated";
      if (!ratingMap.has(ratingKey)) {
        ratingMap.set(ratingKey, { total: 0, movies: 0, tvShows: 0 });
      }
      const rEntry = ratingMap.get(ratingKey);
      rEntry.total += 1;
      if (isMovie) rEntry.movies += 1;
      if (isTV) rEntry.tvShows += 1;

      if (isMovie && typeof rec.duration_value === "number" && rec.duration_value > 0) {
        movieDurations.push(rec.duration_value);
      }

      if (isTV && typeof rec.duration_value === "number" && rec.duration_value > 0) {
        tvSeasonMap.set(rec.duration_value, (tvSeasonMap.get(rec.duration_value) || 0) + 1);
      }
    }

    const moviesPct = totalTitles ? ((moviesCount / totalTitles) * 100).toFixed(1) : "0.0";
    const tvShowsPct = totalTitles ? ((tvShowsCount / totalTitles) * 100).toFixed(1) : "0.0";

    // Yearly sorted series
    const sortedYears = Array.from(yearlyMap.keys()).sort((a, b) => a - b);
    const yearlyGrowth = {
      labels: sortedYears.map(String),
      total: sortedYears.map((y) => yearlyMap.get(y).total),
      movies: sortedYears.map((y) => yearlyMap.get(y).movies),
      tvShows: sortedYears.map((y) => yearlyMap.get(y).tvShows),
    };

    // Top 10 countries
    const topCountryEntries = Array.from(countryMap.entries())
      .sort((a, b) => b[1].total - a[1].total)
      .slice(0, 10);
    const topCountries = {
      labels: topCountryEntries.map(([name]) => name),
      totals: topCountryEntries.map(([, val]) => val.total),
      movies: topCountryEntries.map(([, val]) => val.movies),
      tvShows: topCountryEntries.map(([, val]) => val.tvShows),
    };

    // Top 10 genres
    const topGenreEntries = Array.from(genreMap.entries())
      .sort((a, b) => b[1] - a[1])
      .slice(0, 10);
    const topGenres = {
      labels: topGenreEntries.map(([name]) => name),
      counts: topGenreEntries.map(([, count]) => count),
    };

    // Ratings sorted descending
    const ratingEntries = Array.from(ratingMap.entries()).sort((a, b) => b[1].total - a[1].total);
    const ratings = {
      labels: ratingEntries.map(([name]) => name),
      movies: ratingEntries.map(([, val]) => val.movies),
      tvShows: ratingEntries.map(([, val]) => val.tvShows),
    };

    // Movie duration histogram (15-min bins)
    const binSize = 15;
    const durationHistogram = { labels: [], counts: [] };
    if (movieDurations.length > 0) {
      const minDur = Math.floor(Math.min(...movieDurations) / binSize) * binSize;
      const maxDur = Math.ceil((Math.max(...movieDurations) + 1) / binSize) * binSize;
      const numBins = Math.max(1, Math.ceil((maxDur - minDur) / binSize));
      const counts = new Array(numBins).fill(0);
      for (const dur of movieDurations) {
        const idx = Math.min(numBins - 1, Math.floor((dur - minDur) / binSize));
        counts[idx] += 1;
      }
      for (let i = 0; i < numBins; i += 1) {
        const start = minDur + i * binSize;
        const end = start + binSize;
        durationHistogram.labels.push(`${start}-${end}m`);
        durationHistogram.counts.push(counts[i]);
      }
    }

    // TV Show seasons sorted by season count
    const sortedSeasons = Array.from(tvSeasonMap.keys()).sort((a, b) => a - b);
    const tvSeasons = {
      labels: sortedSeasons.map((s) => `${s} ${s === 1 ? "Season" : "Seasons"}`),
      counts: sortedSeasons.map((s) => tvSeasonMap.get(s)),
    };

    return {
      kpis: {
        totalTitles,
        moviesCount,
        tvShowsCount,
        moviesPct,
        tvShowsPct,
        countriesCount: uniqueCountries.size,
        genresCount: uniqueGenres.size,
        latestReleaseYear,
      },
      typeSplit: {
        labels: ["Movies", "TV Shows"],
        counts: [moviesCount, tvShowsCount],
      },
      yearlyGrowth,
      monthlyAdditions: {
        labels: MONTH_LABELS,
        counts: monthlyCounts,
      },
      topCountries,
      topGenres,
      ratings,
      durationHistogram,
      tvSeasons,
    };
  }

  global.NetflixFilters = {
    populateFilterControls,
    applyFilters,
    applySearch,
    computeDashboardMetrics,
  };
})(window);
