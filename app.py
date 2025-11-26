_content = """from flask import Flask, render_template, jsonify, request, redirect, url_for, send_file
from models import db, AlertHistory, Configuration, init_db, seed_config
from monitor import get_all_metrics, get_system_info, format_bytes
import csv
from io import StringIO
import os
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///system_monitor.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Initialize and seed the database on first run
with app.app_context():
    init_db(app)
    seed_config(app)

# Global flag to control monitoring
monitoring_enabled = True

def check_and_log_alerts(metrics):
    '''Checks current metrics against configured thresholds and logs alerts.'''
    global monitoring_enabled
    if not monitoring_enabled:
        return []

    alerts = []
    config_list = Configuration.query.all()
    
    # Map metric names to their values in the metrics dictionary
    metric_map = {
        'cpu_usage': metrics['cpu'].get('cpu_percent'),
        'memory_usage': metrics['memory'].get('percent'),
        'disk_usage': metrics['disk'].get('percent'),
        'temp_core': metrics['temperature'].get('core_temp'),
        'processes_count': metrics['processes'].get('count'),
    }

    for config in config_list:
        metric_value = metric_map.get(config.metric)
        
        if metric_value is None:
            # Skip if metric is not available (e.g., temperature on some systems)
            continue

        level = None
        threshold_value = None

        if metric_value >= config.critical_threshold:
            level = 'critical'
            threshold_value = config.critical_threshold
        elif metric_value >= config.warning_threshold:
            level = 'warning'
            threshold_value = config.warning_threshold

        if level:
            # Check if an active alert for this metric already exists
            active_alert = AlertHistory.query.filter_by(
                metric=config.metric, 
                is_cleared=False
            ).order_by(AlertHistory.timestamp.desc()).first()

            # Only log a new alert if there is no active alert or the new alert is a higher level
            if not active_alert or active_alert.level != level:
                new_alert = AlertHistory(
                    metric=config.metric,
                    threshold_value=threshold_value,
                    current_value=metric_value,
                    level=level
                )
                db.session.add(new_alert)
                db.session.commit()
                alerts.append(new_alert)
    
    # Retrieve all *active* alerts for display on the dashboard
    active_alerts = AlertHistory.query.filter_by(is_cleared=False).order_by(AlertHistory.timestamp.desc()).all()
    return active_alerts

@app.route('/')
def index():
    '''Main dashboard page.'''
    system_info = get_system_info()
    # Get current active alerts to display on the dashboard
    active_alerts = AlertHistory.query.filter_by(is_cleared=False).order_by(AlertHistory.timestamp.desc()).all()
    
    # Check if any critical alerts exist
    has_critical_alert = any(a.level == 'critical' for a in active_alerts)
    
    return render_template(
        'index.html', 
        system_info=system_info, 
        active_alerts=active_alerts,
        has_critical_alert=has_critical_alert,
        monitoring_enabled=monitoring_enabled
    )

@app.route('/api/metrics')
def api_metrics():
    '''API endpoint for real-time metric data.'''
    metrics = get_all_metrics()
    
    # Check for alerts and update the database
    active_alerts = check_and_log_alerts(metrics)
    
    # Prepare data for the frontend
    data = {
        'metrics': metrics,
        'alerts': [
            {
                'id': a.id,
                'metric': a.metric,
                'level': a.level,
                'current_value': f'{a.current_value:.2f}',
                'threshold_value': f'{a.threshold_value:.2f}',
                'timestamp': a.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            } for a in active_alerts
        ],
        'monitoring_enabled': monitoring_enabled
    }
    
    # Add formatted values for display cards
    data['formatted'] = {
        'cpu_percent': f'{metrics['cpu'].get('cpu_percent', 0):.1f}%',
        'memory_percent': f'{metrics['memory'].get('percent', 0):.1f}%',
        'disk_percent': f'{metrics['disk'].get('percent', 0):.1f}%',
        'temp_core': f'{metrics['temperature'].get('core_temp', 'N/A')}{'°C' if metrics['temperature'].get('core_temp') is not None else ''}',
        'processes_count': metrics['processes'].get('count', 'N/A'),
        'net_sent_rate': format_bytes(metrics['network'].get('bytes_sent_rate', 0)),
        'net_recv_rate': format_bytes(metrics['network'].get('bytes_recv_rate', 0)),
    }
    
    return jsonify(data)

@app.route('/alerts')
def alerts():
    '''Alert history page.'''
    all_alerts = AlertHistory.query.order_by(AlertHistory.timestamp.desc()).all()
    return render_template('alerts.html', alerts=all_alerts)

@app.route('/alerts/clear', methods=['POST'])
def clear_alerts():
    '''Clears all active alerts.'''
    AlertHistory.query.filter_by(is_cleared=False).update({AlertHistory.is_cleared: True})
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/alerts/export')
def export_alerts():
    '''Exports alert history to a CSV file.'''
    alerts = AlertHistory.query.order_by(AlertHistory.timestamp.desc()).all()
    
    si = StringIO()
    cw = csv.writer(si)
    
    # Write header
    cw.writerow(['ID', 'Metric', 'Threshold Value', 'Current Value', 'Level', 'Timestamp', 'Cleared'])
    
    # Write data rows
    for alert in alerts:
        cw.writerow([
            alert.id,
            alert.metric,
            f'{alert.threshold_value:.2f}',
            f'{alert.current_value:.2f}',
            alert.level,
            alert.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            'Yes' if alert.is_cleared else 'No'
        ])
        
    output = si.getvalue()
    
    # Create a response with CSV content
    response = app.make_response(output)
    response.headers["Content-Disposition"] = "attachment; filename=alert_history.csv"
    response.headers["Content-type"] = "text/csv"
    return response

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    '''Configuration page for alert thresholds and monitoring control.'''
    global monitoring_enabled
    
    if request.method == 'POST':
        # Handle threshold updates
        for config in Configuration.query.all():
            warning_key = f'{config.metric}_warning'
            critical_key = f'{config.metric}_critical'
            
            try:
                warning_val = float(request.form.get(warning_key))
                critical_val = float(request.form.get(critical_key))
                
                if warning_val < critical_val:
                    config.warning_threshold = warning_val
                    config.critical_threshold = critical_val
                else:
                    # Simple validation: warning must be less than critical
                    pass # Could add flash message here
            except (ValueError, TypeError):
                pass # Handle missing or invalid input
        
        # Handle monitoring control
        monitoring_status = request.form.get('monitoring_status')
        monitoring_enabled = (monitoring_status == 'enabled')
        
        db.session.commit()
        return redirect(url_for('settings'))

    # GET request
    config_list = Configuration.query.all()
    return render_template(
        'settings.html', 
        config_list=config_list, 
        monitoring_enabled=monitoring_enabled
    )

@app.route('/control_monitoring', methods=['POST'])
def control_monitoring():
    '''Endpoint to start/stop monitoring via AJAX/form.'''
    global monitoring_enabled
    action = request.form.get('action')
    
    if action == 'start':
        monitoring_enabled = True
    elif action == 'stop':
        monitoring_enabled = False
        
    return jsonify({'status': 'success', 'monitoring_enabled': monitoring_enabled})

if __name__ == '__main__':
    # Use a try-except block to ensure psutil is available before running
    try:
        # Check if psutil can get a basic metric
        psutil.cpu_percent(interval=0.1)
    except Exception as e:
        print("="*60)
        print("ERROR: psutil failed to initialize. System monitoring may not work.")
        print(f"Details: {e}")
        print("Please ensure all dependencies are installed and the system supports psutil.")
        print("="*60)
        # Continue running the Flask app, but monitoring will likely fail
        pass

    # The dashboard is accessible via localhost:5000
    app.run(debug=True, host='0.0.0.0', port=5000)
"""
