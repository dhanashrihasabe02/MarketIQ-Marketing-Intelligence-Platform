/**
 * MarketIQ - Dashboard Charts (Chart.js)
 */

document.addEventListener('DOMContentLoaded', function () {
  const chartDataEl = document.getElementById('dashboardChartData');
  if (!chartDataEl) return;

  let chartData = {};
  try {
    chartData = JSON.parse(chartDataEl.textContent);
  } catch (e) {
    console.error('Failed to parse dashboard chart data:', e);
    return;
  }

  // 1. Revenue & Marketing Spend Trend (Line Chart)
  const revenueTrendCanvas = document.getElementById('revenueTrendChart');
  if (revenueTrendCanvas && chartData.time_series) {
    new Chart(revenueTrendCanvas, {
      type: 'line',
      data: {
        labels: chartData.time_series.labels,
        datasets: [
          {
            label: 'Revenue ($)',
            data: chartData.time_series.revenue,
            borderColor: '#2563eb',
            backgroundColor: 'rgba(37, 99, 235, 0.08)',
            fill: true,
            tension: 0.3,
            borderWidth: 2,
            pointRadius: 2,
            pointHoverRadius: 5
          },
          {
            label: 'Marketing Spend ($)',
            data: chartData.time_series.spend,
            borderColor: '#ef4444',
            backgroundColor: 'rgba(239, 68, 68, 0.04)',
            fill: true,
            tension: 0.3,
            borderWidth: 2,
            pointRadius: 2,
            pointHoverRadius: 5
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top', labels: { boxWidth: 12, font: { family: 'Inter', size: 12 } } },
          tooltip: {
            callbacks: {
              label: function (ctx) {
                return `${ctx.dataset.label}: $${Number(ctx.raw).toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
              }
            }
          }
        },
        scales: {
          x: { grid: { display: false } },
          y: {
            beginAtZero: true,
            ticks: {
              callback: function (val) { return '$' + Number(val).toLocaleString(); }
            }
          }
        }
      }
    });
  }

  // 2. Channel Performance Bar Chart (Spend vs Revenue)
  const channelCanvas = document.getElementById('channelChart');
  if (channelCanvas && chartData.channels) {
    new Chart(channelCanvas, {
      type: 'bar',
      data: {
        labels: chartData.channels.labels,
        datasets: [
          {
            label: 'Revenue ($)',
            data: chartData.channels.revenues,
            backgroundColor: '#3b82f6',
            borderRadius: 6
          },
          {
            label: 'Spend ($)',
            data: chartData.channels.spends,
            backgroundColor: '#cbd5e1',
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top', labels: { boxWidth: 12, font: { family: 'Inter', size: 12 } } },
          tooltip: {
            callbacks: {
              label: function (ctx) {
                return `${ctx.dataset.label}: $${Number(ctx.raw).toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
              }
            }
          }
        },
        scales: {
          x: { grid: { display: false } },
          y: {
            beginAtZero: true,
            ticks: {
              callback: function (val) { return '$' + Number(val).toLocaleString(); }
            }
          }
        }
      }
    });
  }

  // 3. Campaign Performance (Horizontal Bar or Doughnut)
  const campaignCanvas = document.getElementById('campaignChart');
  if (campaignCanvas && chartData.campaigns) {
    new Chart(campaignCanvas, {
      type: 'bar',
      data: {
        labels: chartData.campaigns.labels,
        datasets: [
          {
            label: 'Revenue ($)',
            data: chartData.campaigns.revenues,
            backgroundColor: '#10b981',
            borderRadius: 6
          }
        ]
      },
      options: {
        indexAxis: 'y',
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: function (ctx) {
                return `Revenue: $${Number(ctx.raw).toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
              }
            }
          }
        },
        scales: {
          x: {
            beginAtZero: true,
            ticks: {
              callback: function (val) { return '$' + Number(val).toLocaleString(); }
            }
          },
          y: { grid: { display: false } }
        }
      }
    });
  }
});
