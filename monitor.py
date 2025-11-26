import psutil
import platform
import socket
import re
import uuid
import json
from datetime import datetime

def get_system_info():
    """Gathers static system information."""
    try:
        # psutil.virtual_memory().total is in bytes
        total_ram_gb = round(psutil.virtual_memory().total / (1024.0 ** 3), 2)
        
        info = {
            "os": platform.system(),
            "os_version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "cpu_cores": psutil.cpu_count(logical=False),
            "cpu_threads": psutil.cpu_count(logical=True),
            "total_ram": total_ram_gb, # GB
            "boot_time": datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S"),
            "hostname": socket.gethostname(),
            # Note: socket.gethostbyname(socket.gethostname()) might return 127.0.0.1 in some environments
            "ip_address": "N/A (Sandbox limitation)", 
        }
    except Exception as e:
        info = {"error": f"Failed to get system info: {e}"}
    return info

def get_cpu_metrics():
    """Gathers CPU usage metrics."""
    try:
        # CPU usage percentage (all cores) - non-blocking call
        cpu_percent = psutil.cpu_percent(interval=None)
        # Per-core usage - non-blocking call
        cpu_per_core = psutil.cpu_percent(interval=None, percpu=True)
        # CPU frequency
        cpu_freq = psutil.cpu_freq()
        
        metrics = {
            "cpu_percent": cpu_percent,
            "cpu_per_core": cpu_per_core,
            "cpu_freq_current": cpu_freq.current if cpu_freq else None,
            "cpu_freq_max": cpu_freq.max if cpu_freq else None,
        }
    except Exception as e:
        metrics = {"error": f"Failed to get CPU metrics: {e}"}
    return metrics

def get_memory_metrics():
    """Gathers memory usage metrics."""
    try:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        metrics = {
            "total": mem.total,
            "available": mem.available,
            "used": mem.used,
            "free": mem.free,
            "percent": mem.percent,
            "swap_total": swap.total,
            "swap_used": swap.used,
            "swap_free": swap.free,
            "swap_percent": swap.percent,
        }
    except Exception as e:
        metrics = {"error": f"Failed to get memory metrics: {e}"}
    return metrics

def get_disk_metrics():
    """Gathers disk I/O and usage metrics."""
    try:
        # Disk usage for the root partition
        disk_usage = psutil.disk_usage('/')
        
        # Disk I/O counters (since boot)
        disk_io = psutil.disk_io_counters()
        
        metrics = {
            "total": disk_usage.total,
            "used": disk_usage.used,
            "free": disk_usage.free,
            "percent": disk_usage.percent,
            "read_count": disk_io.read_count,
            "write_count": disk_io.write_count,
            "read_bytes": disk_io.read_bytes,
            "write_bytes": disk_io.write_bytes,
        }
    except Exception as e:
        metrics = {"error": f"Failed to get disk metrics: {e}"}
    return metrics

# Global variable to store previous network counters for calculating delta
_previous_net_io = psutil.net_io_counters()

def get_network_metrics():
    """Gathers network activity (upload/download) metrics."""
    global _previous_net_io
    
    try:
        current_net_io = psutil.net_io_counters()
        
        # Calculate delta since last call
        # This assumes the function is called at a regular interval (e.g., 3 seconds)
        bytes_sent_delta = current_net_io.bytes_sent - _previous_net_io.bytes_sent
        bytes_recv_delta = current_net_io.bytes_recv - _previous_net_io.bytes_recv
        
        # Update previous counters
        _previous_net_io = current_net_io
        
        metrics = {
            "bytes_sent_total": current_net_io.bytes_sent,
            "bytes_recv_total": current_net_io.bytes_recv,
            "bytes_sent_rate": bytes_sent_delta, # Rate in bytes/interval
            "bytes_recv_rate": bytes_recv_delta, # Rate in bytes/interval
        }
    except Exception as e:
        metrics = {"error": f"Failed to get network metrics: {e}"}
    return metrics

def get_temperature_metrics():
    """Gathers system temperature metrics (if available)."""
    try:
        temps = psutil.sensors_temperatures()
        core_temp = None
        
        # Try to find a 'core' or 'cpu' temperature
        for name, entries in temps.items():
            for entry in entries:
                if 'core' in name.lower() or 'cpu' in name.lower() or 'package' in name.lower():
                    core_temp = entry.current
                    break
            if core_temp is not None:
                break
        
        metrics = {
            "core_temp": core_temp,
            "all_temps": {name: [e._asdict() for e in entries] for name, entries in temps.items()}
        }
    except AttributeError:
        # psutil.sensors_temperatures() is not available on this system
        metrics = {"core_temp": None, "all_temps": {}}
    except Exception as e:
        metrics = {"error": f"Failed to get temperature metrics: {e}"}
    return metrics

def get_process_metrics():
    """Gathers running processes count."""
    try:
        count = len(psutil.pids())
        metrics = {
            "count": count
        }
    except Exception as e:
        metrics = {"error": f"Failed to get process metrics: {e}"}
    return metrics

def get_all_metrics():
    """Gathers all real-time metrics."""
    metrics = {
        "timestamp": datetime.now().isoformat(),
        "cpu": get_cpu_metrics(),
        "memory": get_memory_metrics(),
        "disk": get_disk_metrics(),
        "network": get_network_metrics(),
        "temperature": get_temperature_metrics(),
        "processes": get_process_metrics(),
    }
    return metrics

# Helper function to format bytes for display
def format_bytes(bytes_val):
    if bytes_val is None:
        return "N/A"
    bytes_val = float(bytes_val)
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_val < 1024.0:
            return f"{bytes_val:.2f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.2f} PB"
