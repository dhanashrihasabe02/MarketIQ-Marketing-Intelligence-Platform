/**
 * MarketIQ - Predictions & ML Forecasting (Chart.js)
 */

document.addEventListener('DOMContentLoaded', function () {
  const chartDataEl = document.getElementById('predictionsChartData');
  if (chartDataEl) {
    let chartData = {};
    try {
      chartData = JSON.parse(chartDataEl.textContent);
    } catch (e) {
      console.error('Failed to parse predictions chart data:', e);
    }

    const forecastCanvas = document.getElementById('forecastChart');
    if (forecastCanvas && chartData.historical_dates) {
      const allLabels = [...chartData.historical_dates, ...chartData.forecast_dates];
      
      // Pad actual data with nulls for the forecast dates
      const actualData = [
        ...chartData.historical_actual,
        ...new Array(chartData.forecast_dates.length).fill(null)
      ];

      // Historical predicted line
      const fittedData = [
        ...chartData.historical_predicted,
        ...new Array(chartData.forecast_dates.length).fill(null)
      ];

      // Future forecast line starts from the last historical point
      const lastHistActual = chartData.historical_actual[chartData.historical_actual.length - 1];
      const forecastSeries = new Array(chartData.historical_dates.length - 1).fill(null);
      forecastSeries.push(lastHistActual);
      forecastSeries.push(...chartData.forecast_revenue);

      new Chart(forecastCanvas, {
        type: 'line',
        data: {
          labels: allLabels,
          datasets: [
            {
              label: 'Historical Actual Revenue ($)',
              data: actualData,
              borderColor: '#0f172a',
              backgroundColor: 'rgba(15, 23, 42, 0.05)',
              borderWidth: 2,
              pointRadius: 2,
              tension: 0.2
            },
            {
              label: 'Regression Fitted Model ($)',
              data: fittedData,
              borderColor: '#94a3b8',
              borderDash: [4, 4],
              borderWidth: 1.5,
              pointRadius: 0,
              tension: 0.2
            },
            {
              label: '14-Day ML Projected Forecast ($)',
              data: forecastSeries,
              borderColor: '#2563eb',
              backgroundColor: 'rgba(37, 99, 235, 0.1)',
              fill: true,
              borderWidth: 2.5,
              pointRadius: 3,
              pointHoverRadius: 6,
              tension: 0.3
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
                  if (ctx.raw === null || ctx.raw === undefined) return '';
                  return ` ${ctx.dataset.label}: $${Number(ctx.raw).toLocaleString('en-US', { minimumFractionDigits: 2 })}`;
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
  }

  // Interactive What-If Budget Simulator
  const simForm = document.getElementById('budgetSimForm');
  if (simForm) {
    simForm.addEventListener('submit', async function (e) {
      e.preventDefault();
      const spendInput = document.getElementById('simSpendInput');
      const spendVal = parseFloat(spendInput.value);

      if (isNaN(spendVal) || spendVal < 0) {
        alert('Please enter a valid marketing spend amount ($0 or greater).');
        return;
      }

      const simBtn = document.getElementById('simSubmitBtn');
      const originalText = simBtn.innerHTML;
      simBtn.disabled = true;
      simBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i> Simulating...';

      try {
        const resp = await fetch('/predictions/simulate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ spend: spendVal })
        });
        const data = await resp.json();

        if (data.success && data.simulation) {
          const s = data.simulation;
          document.getElementById('simResultRevenue').textContent = '$' + s.predicted_revenue.toLocaleString('en-US', { minimumFractionDigits: 2 });
          document.getElementById('simResultConversions').textContent = s.predicted_conversions.toLocaleString();
          document.getElementById('simResultRoas').textContent = s.predicted_roas.toFixed(2) + 'x';
          document.getElementById('simResultProfit').textContent = '$' + s.predicted_profit.toLocaleString('en-US', { minimumFractionDigits: 2 });

          const profitEl = document.getElementById('simResultProfit');
          if (s.predicted_profit >= 0) {
            profitEl.className = 'text-success fw-bold';
          } else {
            profitEl.className = 'text-danger fw-bold';
          }
        } else {
          alert(data.message || 'Simulation failed.');
        }
      } catch (err) {
        console.error('Simulation error:', err);
        alert('An unexpected error occurred during simulation.');
      } finally {
        simBtn.disabled = false;
        simBtn.innerHTML = originalText;
      }
    });
  }
});
