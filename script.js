_content = """// Global variables for Chart.js instances
let cpuChart, memoryChart, diskChart, networkChart;
const MAX_DATA_POINTS = 20; // Max points to show on the chart
const UPDATE_INTERVAL = 3000; // 3 seconds

// Helper function to format bytes for display in tooltips
function formatBytes(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB', 'TB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// 1. Chart Initialization
function initCharts() {
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        animation: false,
        scales: {
            x: {
                type: 'time',
                time: {
                    unit: 'second',
                    displayFormats: {
                        second: 'HH:mm:ss'
                    }
                },
                ticks: {
                    source: 'auto',
                    maxRotation: 0,
                    autoSkip: true
                }
            },
            y: {
                beginAtZero: true,
                max: 100
            }
        },
        plugins: {
            legend: {
                display: false
            }
        }
    };

    // CPU Chart
    cpuChart = new Chart(document.getElementById('cpuChart'), {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'CPU Usage',
                data: [],
                borderColor: 'rgb(75, 192, 192)',
                tension: 0.1,
                fill: true,
                backgroundColor: 'rgba(75, 192, 192, 0.2)'
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                ...commonOptions.scales,
                y: {
                    ...commonOptions.scales.y,
                    title: {
                        display: true,
                        text: 'Usage (%)'
                    }
                }
            }
        }
    });

    // Memory Chart
    memoryChart = new Chart(document.getElementById('memoryChart'), {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Memory Usage',
                data: [],
                borderColor: 'rgb(255, 99, 132)',
                tension: 0.1,
                fill: true,
                backgroundColor: 'rgba(255, 99, 132, 0.2)'
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                ...commonOptions.scales,
                y: {
                    ...commonOptions.scales.y,
                    title: {
                        display: true,
                        text: 'Usage (%)'
                    }
                }
            }
        }
    });

    // Disk Chart
    diskChart = new Chart(document.getElementById('diskChart'), {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Disk Usage',
                data: [],
                borderColor: 'rgb(54, 162, 235)',
                tension: 0.1,
                fill: true,
                backgroundColor: 'rgba(54, 162, 235, 0.2)'
            }]
        },
        options: {
            ...commonOptions,
            scales: {
                ...commonOptions.scales,
                y: {
                    ...commonOptions.scales.y,
                    title: {
                        display: true,
                        text: 'Usage (%)'
                    }
                }
            }
        }
    });

    // Network Chart
    networkChart = new Chart(document.getElementById('networkChart'), {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Upload Rate',
                    data: [],
                    borderColor: 'rgb(255, 159, 64)',
                    tension: 0.1,
                    fill: false,
                    yAxisID: 'y'
                },
                {
                    label: 'Download Rate',
                    data: [],
                    borderColor: 'rgb(153, 102, 255)',
                    tension: 0.1,
                    fill: false,
                    yAxisID: 'y'
                }
            ]
        },
        options: {
            ...commonOptions,
            scales: {
                ...commonOptions.scales,
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Rate (Bytes/s)'
                    },
                    ticks: {
                        callback: function(value) {
                            return formatBytes(value) + '/s';
                        }
                    }
                }
            },
            plugins: {
                ...commonOptions.plugins,
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            let label = context.dataset.label || '';
                            if (label) {
                                label += ': ';
                            }
                            if (context.parsed.y !== null) {
                                label += formatBytes(context.parsed.y) + '/s';
                            }
                            return label;
                        }
                    }
                }
            }
        }
    });
}

// 2. Data Fetching and 3. Dashboard Update
async function fetchAndRenderMetrics() {
    try {
        const response = await fetch('/api/metrics');
        const data = await response.json();
        
        // Check if monitoring is enabled
        if (!data.monitoring_enabled) {
            // If monitoring is disabled, only update the status indicator and stop chart updates
            updateMonitoringStatus(data.monitoring_enabled);
            return;
        }

        const metrics = data.metrics;
        const formatted = data.formatted;
        const timestamp = new Date(metrics.timestamp);

        // 3. Dashboard Update (Metric Cards)
        document.getElementById('cpu-value').textContent = formatted.cpu_percent;
        document.getElementById('memory-value').textContent = formatted.memory_percent;
        document.getElementById('disk-value').textContent = formatted.disk_percent;
        document.getElementById('temp-value').textContent = formatted.temp_core;
        document.getElementById('process-value').textContent = formatted.processes_count;
        document.getElementById('net-sent-value').textContent = formatted.net_sent_rate + '/s';
        document.getElementById('net-recv-value').textContent = formatted.net_recv_rate + '/s';

        // 5. Status/Alert Logic (Metric Cards)
        // Note: The API response does not contain the full config list, so we'll rely on the server-side alert check for the banner
        // For the individual card status, we'll use a simplified check or rely on the server to send the status
        // Since the server checks and logs alerts, we'll check the active alerts list for status
        
        // The server-side check_and_log_alerts function is not returning the config list to the frontend, 
        // which is needed for the `updateStatusIndicator` function to work correctly for non-alerted states.
        // For now, we'll simplify the status indicator logic to rely on the presence of an active alert.
        
        // Update the main alert banner
        updateAlertBanner(data.alerts);
        
        // 4. Chart Update
        updateChart(cpuChart, timestamp, metrics.cpu.cpu_percent);
        updateChart(memoryChart, timestamp, metrics.memory.percent);
        updateChart(diskChart, timestamp, metrics.disk.percent);
        updateNetworkChart(networkChart, timestamp, metrics.network.bytes_sent_rate, metrics.network.bytes_recv_rate);

        // Update monitoring status indicator
        updateMonitoringStatus(data.monitoring_enabled);

    } catch (error) {
        console.error('Error fetching metrics:', error);
        // Optionally show an error message on the dashboard
    }
}

function updateAlertBanner(alerts) {
    const banner = document.getElementById('alert-banner');
    if (!banner) return;

    if (alerts.length > 0) {
        const isCritical = alerts.some(a => a.level === 'critical');
        
        // Rebuild the banner content dynamically
        let content = `<i class="fas fa-exclamation-triangle"></i>
                       <strong>${alerts.length} Active Alert${alerts.length > 1 ? 's' : ''}:</strong>`;
        
        alerts.forEach(alert => {
            // Format metric name: cpu_usage -> Cpu Usage
            const metricName = alert.metric.replace('_', ' ').split(' ').map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
            content += `<span class="alert-item">${metricName} is ${alert.level} (${parseFloat(alert.current_value).toFixed(2)}% > ${parseFloat(alert.threshold_value).toFixed(2)}%)</span>`;
        });

        content += `<form method="POST" action="/alerts/clear" style="display: inline;">
                        <button type="submit" class="btn btn-sm btn-clear">Clear Alerts</button>
                    </form>`;
        
        banner.innerHTML = content;
        banner.classList.remove('alert-warning', 'alert-critical');
        banner.classList.add(isCritical ? 'alert-critical' : 'alert-warning');
        banner.style.display = 'flex';
    } else {
        // Hide the banner if no alerts
        banner.style.display = 'none';
    }
}

function updateChart(chart, label, value) {
    if (chart.data.labels.length >= MAX_DATA_POINTS) {
        chart.data.labels.shift();
        chart.data.datasets.forEach((dataset) => {
            dataset.data.shift();
        });
    }
    
    chart.data.labels.push(label);
    chart.data.datasets[0].data.push(value);
    chart.update();
}

function updateNetworkChart(chart, label, sentRate, recvRate) {
    if (chart.data.labels.length >= MAX_DATA_POINTS) {
        chart.data.labels.shift();
        chart.data.datasets[0].data.shift(); // Upload
        chart.data.datasets[1].data.shift(); // Download
    }
    
    chart.data.labels.push(label);
    chart.data.datasets[0].data.push(sentRate);
    chart.data.datasets[1].data.push(recvRate);
    chart.update();
}

// 6. Monitoring Control
function updateMonitoringStatus(isEnabled) {
    const statusDiv = document.getElementById('monitoring-status');
    const statusText = document.getElementById('monitoring-text');
    const controlBtn = document.getElementById('control-monitoring-btn');

    // Only run if elements exist (i.e., on the index page)
    if (!statusDiv || !controlBtn) return;

    statusDiv.classList.remove('status-green', 'status-red');
    
    if (isEnabled) {
        statusDiv.classList.add('status-green');
        statusText.textContent = 'Active';
        controlBtn.textContent = 'Stop Monitoring';
        controlBtn.classList.remove('btn-success');
        controlBtn.classList.add('btn-danger');
        controlBtn.dataset.action = 'stop';
    } else {
        statusDiv.classList.add('status-red');
        statusText.textContent = 'Inactive';
        controlBtn.textContent = 'Start Monitoring';
        controlBtn.classList.remove('btn-danger');
        controlBtn.classList.add('btn-success');
        controlBtn.dataset.action = 'start';
    }
}

function setupMonitoringControl() {
    const controlBtn = document.getElementById('control-monitoring-btn');
    if (controlBtn) {
        controlBtn.addEventListener('click', async function() {
            const action = this.dataset.action;
            try {
                const response = await fetch('/control_monitoring', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: `action=${action}`
                });
                const result = await response.json();
                if (result.status === 'success') {
                    // Update the global variable and status indicator
                    monitoringEnabled = result.monitoring_enabled;
                    updateMonitoringStatus(monitoringEnabled);
                    if (monitoringEnabled) {
                        // Restart the loop if it was stopped
                        startUpdateLoop();
                    }
                }
            } catch (error) {
                console.error('Error controlling monitoring:', error);
            }
        });
    }
}

// 2. Data Fetching Loop
let updateIntervalId;

function startUpdateLoop() {
    // Clear any existing interval to prevent duplicates
    if (updateIntervalId) {
        clearInterval(updateIntervalId);
    }
    
    // Only start the loop if monitoring is globally enabled
    if (monitoringEnabled) {
        // Fetch immediately on start
        fetchAndRenderMetrics(); 
        
        // Set up the recurring interval
        updateIntervalId = setInterval(() => {
            // Check the global flag inside the interval to allow stopping
            if (monitoringEnabled) {
                fetchAndRenderMetrics();
            } else {
                // If monitoring was disabled via the settings page, stop the interval
                clearInterval(updateIntervalId);
                updateIntervalId = null;
            }
        }, UPDATE_INTERVAL);
    }
}

// Initialization on DOM load
document.addEventListener('DOMContentLoaded', function() {
    // Only initialize charts and loop on the index page
    if (document.getElementById('cpuChart')) {
        initCharts();
        setupMonitoringControl();
        startUpdateLoop();
    }
});"""
