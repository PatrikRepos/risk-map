/**
 * Insurance Risk Map - Plotly Visualization
 * Shows risk premium deviation on a real map backdrop
 * Supports fire, water, and storm risk types
 */

// State
let terrainData = null;
let currentRiskType = 'fire';

// Risk type display names and colors
const RISK_TYPE_CONFIG = {
    fire: {
        label: 'Fire',
        subtitle: 'Germany - Fire Insurance Premium Deviation vs Competitors',
        colorbarTitle: 'Fire Premium<br>Deviation (%)',
        colorscale: [
            [0, 'rgb(69, 117, 180)'],
            [0.25, 'rgb(145, 191, 219)'],
            [0.5, 'rgb(255, 255, 191)'],
            [0.75, 'rgb(252, 141, 89)'],
            [1, 'rgb(215, 48, 39)']
        ]
    },
    water: {
        label: 'Water',
        subtitle: 'Germany - Water/Flood Insurance Premium Deviation vs Competitors',
        colorbarTitle: 'Water Premium<br>Deviation (%)',
        colorscale: [
            [0, 'rgb(69, 117, 180)'],
            [0.25, 'rgb(145, 191, 219)'],
            [0.5, 'rgb(255, 255, 191)'],
            [0.75, 'rgb(252, 141, 89)'],
            [1, 'rgb(215, 48, 39)']
        ]
    },
    storm: {
        label: 'Storm',
        subtitle: 'Germany - Storm Insurance Premium Deviation vs Competitors',
        colorbarTitle: 'Storm Premium<br>Deviation (%)',
        colorscale: [
            [0, 'rgb(69, 117, 180)'],
            [0.25, 'rgb(145, 191, 219)'],
            [0.5, 'rgb(255, 255, 191)'],
            [0.75, 'rgb(252, 141, 89)'],
            [1, 'rgb(215, 48, 39)']
        ]
    }
};

// DOM Elements
const plotElement = document.getElementById('terrain-plot');
const detailPanel = document.getElementById('detail-panel');
const panelContent = document.getElementById('panel-content');
const closeButton = document.getElementById('close-panel');
const statsElement = document.getElementById('stats');
const subtitleElement = document.getElementById('subtitle');
const riskTypeButtons = document.querySelectorAll('.risk-type-btn');

/**
 * Fetch terrain data from the API
 */
async function fetchTerrainData(riskType) {
    const response = await fetch(`/api/terrain-data?risk_type=${riskType}`);
    return await response.json();
}

/**
 * Fetch detailed data for a specific PLZ
 */
async function fetchPLZDetail(plz, riskType) {
    const response = await fetch(`/api/plz/${plz}?risk_type=${riskType}`);
    return await response.json();
}

/**
 * Fetch summary statistics
 */
async function fetchSummary(riskType) {
    const response = await fetch(`/api/summary?risk_type=${riskType}`);
    return await response.json();
}

/**
 * Fetch pricing history for a PLZ
 */
async function fetchPricingHistory(plz, riskType) {
    const response = await fetch(`/api/plz/${plz}/history?risk_type=${riskType}`);
    return await response.json();
}

/**
 * Create the map visualization with OpenStreetMap backdrop
 */
function createMapPlot(data, riskType) {
    const riskConfig = RISK_TYPE_CONFIG[riskType];
    const riskLabel = riskConfig.label;

    // Create hover text for data points
    const hoverText = data.plz.map((plz, i) => {
        const deviation = data.deviation[i];
        const sign = deviation >= 0 ? '+' : '';
        const companyPremium = data.company_risk_premium[i];
        const competitorPremium = data.competitor_risk_premium[i];
        return `<b>PLZ: ${plz}</b><br>` +
               `Region: ${data.region[i]}<br>` +
               `Our ${riskLabel} Premium: ${companyPremium.toFixed(1)}%<br>` +
               `Competitor Avg: ${competitorPremium.toFixed(1)}%<br>` +
               `<b>Deviation: ${sign}${deviation.toFixed(1)}%</b>`;
    });

    // Calculate marker sizes based on absolute deviation
    const markerSizes = data.deviation.map(d => {
        const absDeviation = Math.abs(d);
        return 8 + (absDeviation / 30) * 12;  // Scale from 8 to 20
    });

    const mapTrace = {
        type: 'scattermapbox',
        mode: 'markers',
        lat: data.lat,
        lon: data.lon,
        text: hoverText,
        hoverinfo: 'text',
        marker: {
            size: markerSizes,
            color: data.z,
            colorscale: riskConfig.colorscale,
            cmin: -30,
            cmax: 30,
            colorbar: {
                title: {
                    text: riskConfig.colorbarTitle,
                    side: 'right'
                },
                ticksuffix: '%',
                tickvals: [-30, -15, 0, 15, 30],
                len: 0.6,
                y: 0.5
            },
            opacity: 0.85
        },
        customdata: data.plz
    };

    const layout = {
        mapbox: {
            style: 'open-street-map',
            center: {
                lat: 51.1657,  // Germany center
                lon: 10.4515
            },
            zoom: 5.3
        },
        margin: { l: 0, r: 0, t: 0, b: 0 },
        paper_bgcolor: 'rgba(0,0,0,0)',
        showlegend: false
    };

    const config = {
        responsive: true,
        displayModeBar: true,
        modeBarButtonsToRemove: ['toImage', 'sendDataToCloud', 'select2d', 'lasso2d'],
        displaylogo: false
    };

    Plotly.newPlot(plotElement, [mapTrace], layout, config);

    // Add click handler
    plotElement.on('plotly_click', handlePlotClick);
}

/**
 * Handle click on plot point
 */
async function handlePlotClick(eventData) {
    if (eventData.points && eventData.points.length > 0) {
        const point = eventData.points[0];
        const plz = point.customdata;

        if (plz) {
            showDetailPanel(plz);
        }
    }
}

/**
 * Show detail panel with PLZ information
 */
async function showDetailPanel(plz) {
    detailPanel.classList.add('visible');
    panelContent.innerHTML = '<p class="loading">Loading...</p>';

    const riskConfig = RISK_TYPE_CONFIG[currentRiskType];
    const riskLabel = riskConfig.label;

    try {
        // Fetch both detail and history data in parallel
        const [data, history] = await Promise.all([
            fetchPLZDetail(plz, currentRiskType),
            fetchPricingHistory(plz, currentRiskType)
        ]);

        if (data.error) {
            panelContent.innerHTML = `<p class="error">${data.error}</p>`;
            return;
        }

        const sign = data.deviation_percent >= 0 ? '+' : '';
        const deviationClass = data.deviation_percent >= 0 ? 'positive' : 'negative';
        const premiumDiff = data.company_risk_premium_percent - data.competitor_risk_premium_percent;
        const premiumDiffSign = premiumDiff >= 0 ? '+' : '';

        panelContent.innerHTML = `
            <div class="detail-section">
                <h3>Location</h3>
                <div class="detail-row">
                    <span class="label">PLZ Code:</span>
                    <span class="value">${data.plz}</span>
                </div>
                <div class="detail-row">
                    <span class="label">Region:</span>
                    <span class="value">${data.region_name}</span>
                </div>
                <div class="detail-row">
                    <span class="label">Coordinates:</span>
                    <span class="value">${data.latitude.toFixed(4)}, ${data.longitude.toFixed(4)}</span>
                </div>
            </div>

            <div class="detail-section">
                <h3>${riskLabel} Risk Premium Comparison</h3>
                <div class="deviation-display ${deviationClass}">
                    <span class="deviation-value">${sign}${data.deviation_percent.toFixed(1)}%</span>
                    <span class="deviation-label">vs Competitors</span>
                </div>
                <div class="detail-row">
                    <span class="label">Our ${riskLabel} Premium:</span>
                    <span class="value price">${data.company_risk_premium_percent.toFixed(1)}%</span>
                </div>
                <div class="detail-row">
                    <span class="label">Competitor Avg:</span>
                    <span class="value">${data.competitor_risk_premium_percent.toFixed(1)}%</span>
                </div>
                <div class="detail-row">
                    <span class="label">Difference:</span>
                    <span class="value ${deviationClass}">${premiumDiffSign}${premiumDiff.toFixed(1)} pp</span>
                </div>
            </div>

            <div class="detail-section">
                <h3>Tariff Breakdown</h3>
                <div class="tariff-comparison">
                    <div class="tariff-column">
                        <div class="tariff-header">Our Tariffs</div>
                        <div class="detail-row">
                            <span class="label">Base (no ${riskLabel.toLowerCase()}):</span>
                            <span class="value">${data.company_base_tariff.toFixed(2)} EUR</span>
                        </div>
                        <div class="detail-row">
                            <span class="label">With ${riskLabel}:</span>
                            <span class="value price">${data.company_risk_tariff.toFixed(2)} EUR</span>
                        </div>
                    </div>
                    <div class="tariff-column">
                        <div class="tariff-header">Competitor Avg</div>
                        <div class="detail-row">
                            <span class="label">Base (no ${riskLabel.toLowerCase()}):</span>
                            <span class="value">${data.competitor_base_tariff.toFixed(2)} EUR</span>
                        </div>
                        <div class="detail-row">
                            <span class="label">With ${riskLabel}:</span>
                            <span class="value">${data.competitor_risk_tariff.toFixed(2)} EUR</span>
                        </div>
                    </div>
                </div>
            </div>

            <div class="detail-section">
                <h3>${riskLabel} Premium History (24 Months)</h3>
                <div id="price-history-chart" class="price-chart"></div>
            </div>
        `;

        // Render the pricing history chart
        if (history && !history.error) {
            renderPriceHistoryChart(history);
        }
    } catch (error) {
        panelContent.innerHTML = `<p class="error">Failed to load details: ${error.message}</p>`;
    }
}

/**
 * Render risk premium history chart using Plotly
 */
function renderPriceHistoryChart(history) {
    const chartElement = document.getElementById('price-history-chart');
    if (!chartElement) return;

    const riskLabel = RISK_TYPE_CONFIG[currentRiskType].label;

    const companyTrace = {
        x: history.months,
        y: history.company_premiums,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Our Premium',
        line: {
            color: '#2563eb',
            width: 2.5
        },
        marker: {
            size: 5
        }
    };

    const competitorAvgTrace = {
        x: history.months,
        y: history.competitor_avg_premiums,
        type: 'scatter',
        mode: 'lines+markers',
        name: 'Competitor Avg',
        line: {
            color: '#1e293b',
            width: 2,
            dash: 'dash'
        },
        marker: {
            size: 4
        }
    };

    const competitorATrace = {
        x: history.months,
        y: history.competitor_a_premiums,
        type: 'scatter',
        mode: 'lines',
        name: 'Competitor A',
        line: {
            color: '#dc2626',
            width: 1.5
        }
    };

    const competitorBTrace = {
        x: history.months,
        y: history.competitor_b_premiums,
        type: 'scatter',
        mode: 'lines',
        name: 'Competitor B',
        line: {
            color: '#16a34a',
            width: 1.5
        }
    };

    const competitorCTrace = {
        x: history.months,
        y: history.competitor_c_premiums,
        type: 'scatter',
        mode: 'lines',
        name: 'Competitor C',
        line: {
            color: '#9333ea',
            width: 1.5
        }
    };

    const layout = {
        margin: { l: 50, r: 20, t: 10, b: 40 },
        height: 280,
        xaxis: {
            type: 'category',
            tickangle: -45,
            tickfont: { size: 9 },
            nticks: 8
        },
        yaxis: {
            title: {
                text: `${riskLabel} Premium %`,
                font: { size: 10 }
            },
            tickfont: { size: 9 },
            ticksuffix: '%'
        },
        legend: {
            orientation: 'h',
            y: 1.25,
            x: 0.5,
            xanchor: 'center',
            font: { size: 9 }
        },
        paper_bgcolor: 'rgba(0,0,0,0)',
        plot_bgcolor: 'rgba(248,250,252,1)',
        hovermode: 'x unified'
    };

    const config = {
        responsive: true,
        displayModeBar: false
    };

    Plotly.newPlot(chartElement, [companyTrace, competitorAvgTrace, competitorATrace, competitorBTrace, competitorCTrace], layout, config);
}

/**
 * Hide detail panel
 */
function hideDetailPanel() {
    detailPanel.classList.remove('visible');
}

/**
 * Load and display summary statistics
 */
async function loadSummary(riskType) {
    const riskLabel = RISK_TYPE_CONFIG[riskType].label;
    try {
        const summary = await fetchSummary(riskType);
        statsElement.innerHTML = `
            <span>${summary.total_plz_codes} PLZ codes</span>
            <span class="separator">|</span>
            <span>Deviation: ${summary.deviation_min.toFixed(1)}% to +${summary.deviation_max.toFixed(1)}%</span>
            <span class="separator">|</span>
            <span>Avg ${riskLabel} Premium: ${summary.premium_avg.toFixed(1)}%</span>
        `;
    } catch (error) {
        statsElement.innerHTML = '<span>Failed to load statistics</span>';
    }
}

/**
 * Switch to a different risk type
 */
async function switchRiskType(riskType) {
    if (riskType === currentRiskType) return;

    currentRiskType = riskType;

    // Update button states
    riskTypeButtons.forEach(btn => {
        const isActive = btn.dataset.riskType === riskType;
        btn.classList.toggle('active', isActive);
        btn.setAttribute('aria-selected', isActive.toString());
    });

    // Update subtitle
    subtitleElement.textContent = RISK_TYPE_CONFIG[riskType].subtitle;

    // Hide detail panel when switching risk types
    hideDetailPanel();

    // Reload map data
    try {
        terrainData = await fetchTerrainData(riskType);
        createMapPlot(terrainData, riskType);
        await loadSummary(riskType);
    } catch (error) {
        console.error('Failed to switch risk type:', error);
        plotElement.innerHTML = `<p class="error">Failed to load map data: ${error.message}</p>`;
    }
}

/**
 * Initialize the application
 */
async function init() {
    try {
        // Load terrain data
        terrainData = await fetchTerrainData(currentRiskType);
        createMapPlot(terrainData, currentRiskType);

        // Load summary stats
        await loadSummary(currentRiskType);

        // Set up event listeners
        closeButton.addEventListener('click', hideDetailPanel);

        // Risk type button handlers
        riskTypeButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                switchRiskType(btn.dataset.riskType);
            });
        });

        // Close panel on escape key
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                hideDetailPanel();
            }
        });

    } catch (error) {
        console.error('Failed to initialize:', error);
        plotElement.innerHTML = `<p class="error">Failed to load map data: ${error.message}</p>`;
    }
}

// Start the application
document.addEventListener('DOMContentLoaded', init);
