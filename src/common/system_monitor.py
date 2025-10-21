import psutil
import platform
import threading
import time
import logging
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from datetime import datetime

@dataclass
class SystemMetrics:
    """Data class for system metrics."""
    timestamp: datetime
    cpu_percent: float
    memory_percent: float
    disk_usage: float
    network_sent: int
    network_received: int
    processes: int
    temperature: Optional[float] = None

class SystemMonitor:
    """Monitors system resources and performance."""
    
    def __init__(self, interval: int = 5):
        self.interval = interval  # seconds
        self.is_monitoring = False
        self.metrics_history: List[SystemMetrics] = []
        self.max_history_size = 1000  # Keep last 1000 measurements
        self.callbacks: List[Callable[[SystemMetrics], None]] = []
        self.logger = logging.getLogger(__name__)
        
        # Initialize network counters
        self.last_net_io = psutil.net_io_counters()
        self.monitor_thread: Optional[threading.Thread] = None

    def start(self) -> None:
        """Start system monitoring."""
        if not self.is_monitoring:
            self.is_monitoring = True
            self.monitor_thread = threading.Thread(target=self._monitor_loop)
            self.monitor_thread.daemon = True
            self.monitor_thread.start()
            self.logger.info("System monitoring started")

    def stop(self) -> None:
        """Stop system monitoring."""
        self.is_monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join()
        self.logger.info("System monitoring stopped")

    def add_callback(self, callback: Callable[[SystemMetrics], None]) -> None:
        """Add callback for metric updates."""
        self.callbacks.append(callback)

    def get_current_metrics(self) -> SystemMetrics:
        """Get current system metrics."""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            net_io = psutil.net_io_counters()
            
            # Calculate network throughput
            sent = net_io.bytes_sent - self.last_net_io.bytes_sent
            received = net_io.bytes_recv - self.last_net_io.bytes_recv
            self.last_net_io = net_io
            
            # Get CPU temperature if available
            temp = None
            if hasattr(psutil, "sensors_temperatures"):
                temps = psutil.sensors_temperatures()
                if temps:
                    # Get the first available temperature
                    first_temp = next(iter(temps.values()))[0]
                    temp = first_temp.current
            
            metrics = SystemMetrics(
                timestamp=datetime.now(),
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                disk_usage=disk.percent,
                network_sent=sent,
                network_received=received,
                processes=len(psutil.pids()),
                temperature=temp
            )
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error getting system metrics: {e}")
            raise

    def get_process_info(self, pid: int) -> Optional[Dict]:
        """Get detailed information about a specific process."""
        try:
            process = psutil.Process(pid)
            return {
                'name': process.name(),
                'cpu_percent': process.cpu_percent(),
                'memory_percent': process.memory_percent(),
                'status': process.status(),
                'create_time': datetime.fromtimestamp(process.create_time()),
                'username': process.username(),
                'cmdline': process.cmdline()
            }
        except psutil.NoSuchProcess:
            return None
        except Exception as e:
            self.logger.error(f"Error getting process info: {e}")
            return None

    def get_network_connections(self) -> List[Dict]:
        """Get list of network connections."""
        connections = []
        try:
            for conn in psutil.net_connections():
                connections.append({
                    'local_address': conn.laddr,
                    'remote_address': conn.raddr,
                    'status': conn.status,
                    'pid': conn.pid
                })
            return connections
        except Exception as e:
            self.logger.error(f"Error getting network connections: {e}")
            return []

    def get_system_info(self) -> Dict:
        """Get general system information."""
        return {
            'platform': platform.platform(),
            'processor': platform.processor(),
            'python_version': platform.python_version(),
            'machine': platform.machine(),
            'node': platform.node(),
            'boot_time': datetime.fromtimestamp(psutil.boot_time()),
            'cpu_count': psutil.cpu_count(),
            'memory_total': psutil.virtual_memory().total,
            'disk_total': psutil.disk_usage('/').total
        }

    def _monitor_loop(self) -> None:
        """Main monitoring loop."""
        while self.is_monitoring:
            try:
                metrics = self.get_current_metrics()
                
                # Add to history
                self.metrics_history.append(metrics)
                if len(self.metrics_history) > self.max_history_size:
                    self.metrics_history.pop(0)
                
                # Notify callbacks
                for callback in self.callbacks:
                    try:
                        callback(metrics)
                    except Exception as e:
                        self.logger.error(f"Error in monitoring callback: {e}")
                
                time.sleep(self.interval)
                
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                time.sleep(self.interval)

    def get_metrics_history(self, 
                          minutes: Optional[int] = None) -> List[SystemMetrics]:
        """Get metrics history, optionally limited to last N minutes."""
        if minutes is None:
            return self.metrics_history
        
        cutoff_time = datetime.now().timestamp() - (minutes * 60)
        return [m for m in self.metrics_history 
                if m.timestamp.timestamp() > cutoff_time]

    def get_resource_usage_by_process(self) -> List[Dict]:
        """Get resource usage for all running processes."""
        process_list = []
        for pid in psutil.pids():
            try:
                process = psutil.Process(pid)
                process_list.append({
                    'pid': pid,
                    'name': process.name(),
                    'cpu_percent': process.cpu_percent(),
                    'memory_percent': process.memory_percent(),
                    'status': process.status(),
                    'username': process.username()
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return process_list

# Example usage:
if __name__ == "__main__":
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Create monitor instance
    monitor = SystemMonitor(interval=5)
    
    # Example callback
    def print_metrics(metrics: SystemMetrics):
        print(f"CPU: {metrics.cpu_percent}% | "
              f"Memory: {metrics.memory_percent}% | "
              f"Disk: {metrics.disk_usage}%")
    
    # Add callback and start monitoring
    monitor.add_callback(print_metrics)
    monitor.start()
    
    try:
        # Run for 30 seconds
        time.sleep(30)
    finally:
        monitor.stop()
