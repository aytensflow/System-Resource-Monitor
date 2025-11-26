_content = """# System Resource Monitor with Web Dashboard

A comprehensive, real-time system resource monitoring dashboard with alerting capabilities, built with Python (Flask, psutil) and a modern web frontend (HTML, CSS, Chart.js).

## Features

1.  **Real-time Monitoring:** Tracks CPU, Memory, Disk I/O, Network activity, System Temperature, and Running Processes.
2.  **Web Dashboard:** Live updating graphs (every 3 seconds) powered by Chart.js, color-coded status indicators, and responsive design.
3.  **Alert System:** Configurable thresholds for key metrics, visual alerts on the dashboard, and alert history stored in an SQLite database.
4.  **Configuration:** Settings page to adjust alert thresholds and control monitoring start/stop.
5.  **Data Export:** Option to export the full alert history to a CSV file.

## Project Structure

```
system_monitor/
├── app.py              # Main Flask application and routing
├── monitor.py          # System monitoring functions using psutil
├── models.py           # SQLAlchemy models for AlertHistory and Configuration
├── requirements.txt    # Python dependencies
├── README.md           # This documentation file
├── system_monitor.db   # SQLite database file (created on first run)
├── templates/
│   ├── base.html       # Base template for common structure
│   ├── index.html      # Main dashboard page
│   ├── alerts.html     # Alert history page
│   └── settings.html   # Configuration page
└── static/
    ├── style.css       # Modern, professional styling (dark/light theme support)
    └── script.js       # Frontend logic, AJAX updates, and Chart.js integration
```

## Setup and Installation

### Prerequisites

*   Python 3.6+
*   `pip` (Python package installer)

### Steps

1.  **Navigate to the project directory:**
    ```bash
    cd system_monitor
    ```

2.  **Install Python Dependencies:**
    The project uses `Flask`, `psutil`, and `Flask-SQLAlchemy`.
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: If you encounter permission errors, you may need to use `sudo pip install -r requirements.txt` or install within a virtual environment.)*

3.  **Run the Application:**
    The Flask application will automatically initialize the SQLite database (`system_monitor.db`) and seed the default configuration on the first run.
    ```bash
    python3 app.py
    ```

4.  **Access the Dashboard:**
    Open your web browser and navigate to:
    [http://localhost:5000](http://localhost:5000)

## Usage

### Dashboard (`/`)
*   View real-time metric cards and status indicators.
*   Observe live-updating graphs for CPU, Memory, Disk, and Network.
*   A banner will appear at the top for any active **Warning** or **Critical** alerts.
*   Use the **Start/Stop Monitoring** button to control data collection.

### Alerts (`/alerts`)
*   View a historical log of all triggered alerts.
*   Alerts are color-coded by severity (Warning/Critical).
*   Use the **Export to CSV** button to download the full history.
*   Active alerts can be cleared from the Dashboard or the Alerts page.

### Settings (`/settings`)
*   **Monitoring Control:** Toggle the global monitoring status.
*   **Alert Thresholds:** Adjust the **Warning** and **Critical** percentage thresholds for each monitored metric. Changes are saved to the database and take effect immediately.

## Technology Details

*   **Backend:** Python 3, Flask
*   **Monitoring:** `psutil` library for cross-platform system information.
*   **Database:** SQLite, managed by `Flask-SQLAlchemy` for alert history and configuration persistence.
*   **Frontend:** HTML5, CSS3 (with dark/light theme support), and JavaScript.
*   **Charting:** [Chart.js](https://www.chartjs.org/) is used for the responsive, real-time line graphs.
*   **Real-time Updates:** Data is fetched every 3 seconds via an AJAX call to the `/api/metrics` endpoint.
"""
