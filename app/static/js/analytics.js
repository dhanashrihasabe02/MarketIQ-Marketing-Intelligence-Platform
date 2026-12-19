/**
 * MarketIQ - Analytics Charts (Chart.js)
 */

document.addEventListener('DOMContentLoaded', function () {
  const chartDataEl = document.getElementById('analyticsChartsJson');
  if (!chartDataEl) return;

  let data = {};
  try {
    data = JSON.parse(chartDataEl.textContent);
  } catch (e) {
    console.error('Failed to parse analytics chart json:', e);
    return;
  }

  // 1. Channel Revenue Share (Doughnut Chart)
  const shareCanvas = document.getElementById('channelShareChart');
  if (shareCanvas && data.channels) {
    new Chart(shareCanvas, {
      type: 'doughnut',
      data: {
        labels: data.channels.labels,
        datasets: [{
          data: data.channels.revenues,
          backgroundColor: [
            '#2563eb', '#38bdf8', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#64748b'
          ],
          borderWidth: 2,
          borderColor: '#ffffff'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'right', labels: { boxWidth: 12, font: { family: 'Inter', size: 12 } } },
          tooltip: {
            callbacks: {
              label: function (ctx) {
                return ` ${ctx.label}: $${Number(ctx.raw).toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
              }
            }
          }
        },
        cutout: '65%'
      }
    });
  }

  // 2. Channel ROAS Comparison Bar Chart
  const roasCanvas = document.getElementById('channelRoasChart');
  if (roasCanvas && data.channels) {
    new Chart(roasCanvas, {
      type: 'bar',
      data: {
        labels: data.channels.labels,
        datasets: [{
          label: 'ROAS (Return on Ad Spend)',
          data: data.channels.roas,
          backgroundColor: data.channels.roas.map(v => v >= 3.0 ? '#10b981' : (v >= 1.5 ? '#3b82f6' : '#ef4444')),
          borderRadius: 6
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: function (ctx) { return ` ROAS: ${ctx.raw}x`; }
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            ticks: {
              callback: function (val) { return val + 'x'; }
            }
          },
          x: { grid: { display: false } }
        }
      }
    });
  }

  // 3. Monthly Revenue & Profit
  const monthlyCanvas = document.getElementById('monthlyGrowthChart');
  if (monthlyCanvas && data.monthly) {
    new Chart(monthlyCanvas, {
      type: 'bar',
      data: {
        labels: data.monthly.labels,
        datasets: [
          {
            label: 'Monthly Revenue ($)',
            data: data.monthly.revenue,
            backgroundColor: '#2563eb',
            borderRadius: 6
          },
          {
            label: 'Net Return / Profit ($)',
            data: data.monthly.profit,
            backgroundColor: '#10b981',
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top', labels: { boxWidth: 12 } },
          tooltip: {
            callbacks: {
              label: function (ctx) {
                return ` ${ctx.dataset.label}: $${Number(ctx.raw).toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
              }
            }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            ticks: {
              callback: function (val) { return '$' + Number(val).toLocaleString(); }
            }
          },
          x: { grid: { display: false } }
        }
      }
    });
  }
});
