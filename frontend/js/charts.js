/**
 * charts.js
 * Renders and updates all 9 interactive Chart.js visualizations using computed metrics.
 */
(function (global) {
  "use strict";

  const PALETTE = {
    red: "#E50914",
    redSoft: "rgba(229, 9, 20, 0.22)",
    blue: "#3B82F6",
    blueSoft: "rgba(59, 130, 246, 0.22)",
    teal: "#14B8A6",
    amber: "#F59E0B",
    slate: "#9CA3AF",
    grid: "rgba(255, 255, 255, 0.08)",
    text: "#B3B3B3",
    title: "#FFFFFF",
  };

  const chartInstances = {};

  function configureChartDefaults() {
    if (!global.Chart) return;
    Chart.defaults.color = PALETTE.text;
    Chart.defaults.font.family = '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif';
    Chart.defaults.plugins.legend.labels.boxWidth = 12;
    Chart.defaults.plugins.legend.labels.padding = 14;
    Chart.defaults.plugins.tooltip.backgroundColor = "rgba(18, 18, 18, 0.95)";
    Chart.defaults.plugins.tooltip.borderColor = "#333333";
    Chart.defaults.plugins.tooltip.borderWidth = 1;
    Chart.defaults.plugins.tooltip.padding = 10;
  }

  function upsertChart(canvasId, config) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !global.Chart) return;
    if (chartInstances[canvasId]) {
      chartInstances[canvasId].destroy();
    }
    chartInstances[canvasId] = new Chart(canvas, config);
  }

  function commonAxisOptions(stacked = false) {
    return {
      x: {
        stacked,
        grid: { color: PALETTE.grid },
        ticks: { color: PALETTE.text },
      },
      y: {
        stacked,
        beginAtZero: true,
        grid: { color: PALETTE.grid },
        ticks: { color: PALETTE.text },
      },
    };
  }

  function renderAllCharts(metrics) {
    configureChartDefaults();

    // 1. Year-wise Content Growth (Line Chart)
    upsertChart("chart-yearly-growth", {
      type: "line",
      data: {
        labels: metrics.yearlyGrowth.labels,
        datasets: [
          {
            label: "Total Added",
            data: metrics.yearlyGrowth.total,
            borderColor: PALETTE.title,
            backgroundColor: "rgba(255, 255, 255, 0.1)",
            borderWidth: 2.2,
            tension: 0.3,
            pointRadius: 3,
          },
          {
            label: "Movies",
            data: metrics.yearlyGrowth.movies,
            borderColor: PALETTE.red,
            backgroundColor: PALETTE.redSoft,
            borderWidth: 2.4,
            fill: true,
            tension: 0.3,
            pointRadius: 3,
          },
          {
            label: "TV Shows",
            data: metrics.yearlyGrowth.tvShows,
            borderColor: PALETTE.blue,
            backgroundColor: PALETTE.blueSoft,
            borderWidth: 2.4,
            fill: true,
            tension: 0.3,
            pointRadius: 3,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        scales: commonAxisOptions(false),
      },
    });

    // 2. Movies vs TV Shows (Doughnut Chart)
    upsertChart("chart-type-split", {
      type: "doughnut",
      data: {
        labels: metrics.typeSplit.labels,
        datasets: [
          {
            data: metrics.typeSplit.counts,
            backgroundColor: [PALETTE.red, PALETTE.blue],
            borderColor: "#1F1F1F",
            borderWidth: 3,
            hoverOffset: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        cutout: "62%",
        plugins: {
          legend: { position: "bottom" },
        },
      },
    });

    // 3. Monthly Content Additions (Bar + Line feel)
    upsertChart("chart-monthly-additions", {
      type: "bar",
      data: {
        labels: metrics.monthlyAdditions.labels,
        datasets: [
          {
            label: "Titles Added",
            data: metrics.monthlyAdditions.counts,
            backgroundColor: PALETTE.red,
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: commonAxisOptions(false),
      },
    });

    // 4. Top 10 Countries (Horizontal Bar)
    upsertChart("chart-top-countries", {
      type: "bar",
      data: {
        labels: metrics.topCountries.labels,
        datasets: [
          {
            label: "Total Titles",
            data: metrics.topCountries.totals,
            backgroundColor: PALETTE.red,
            borderRadius: 5,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: commonAxisOptions(false),
      },
    });

    // 5. Country-wise Content Comparison (Stacked Horizontal Bar)
    upsertChart("chart-country-comparison", {
      type: "bar",
      data: {
        labels: metrics.topCountries.labels,
        datasets: [
          {
            label: "Movies",
            data: metrics.topCountries.movies,
            backgroundColor: PALETTE.red,
            borderRadius: 4,
          },
          {
            label: "TV Shows",
            data: metrics.topCountries.tvShows,
            backgroundColor: PALETTE.blue,
            borderRadius: 4,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        scales: commonAxisOptions(true),
      },
    });

    // 6. Top 10 Genres (Horizontal Bar)
    upsertChart("chart-top-genres", {
      type: "bar",
      data: {
        labels: metrics.topGenres.labels,
        datasets: [
          {
            label: "Titles",
            data: metrics.topGenres.counts,
            backgroundColor: PALETTE.teal,
            borderRadius: 5,
          },
        ],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: commonAxisOptions(false),
      },
    });

    // 7. Rating Distribution (Stacked Bar by Type)
    upsertChart("chart-ratings", {
      type: "bar",
      data: {
        labels: metrics.ratings.labels,
        datasets: [
          {
            label: "Movies",
            data: metrics.ratings.movies,
            backgroundColor: PALETTE.red,
            borderRadius: 4,
          },
          {
            label: "TV Shows",
            data: metrics.ratings.tvShows,
            backgroundColor: PALETTE.blue,
            borderRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: commonAxisOptions(true),
      },
    });

    // 8. Movie Duration Distribution (Histogram Bar)
    upsertChart("chart-movie-duration", {
      type: "bar",
      data: {
        labels: metrics.durationHistogram.labels,
        datasets: [
          {
            label: "Movies",
            data: metrics.durationHistogram.counts,
            backgroundColor: PALETTE.amber,
            borderRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: commonAxisOptions(false),
      },
    });

    // 9. TV Show Season Distribution (Bar)
    upsertChart("chart-tv-seasons", {
      type: "bar",
      data: {
        labels: metrics.tvSeasons.labels,
        datasets: [
          {
            label: "TV Shows",
            data: metrics.tvSeasons.counts,
            backgroundColor: PALETTE.blue,
            borderRadius: 4,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: commonAxisOptions(false),
      },
    });
  }

  global.NetflixCharts = {
    renderAllCharts,
  };
})(window);
