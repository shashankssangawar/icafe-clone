import psutil
import platform
import threading
import time
import logging
from typing import Dict, List, Optional, Callable
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ComputerStatus:
    """Data class for computer status."""
    id: int
    name: str
    ip_address: str
    mac_address: str
    status: str  # available, in_use, maintenance, offline
    last_update: datetime
    metrics: Optional[Dict] = None

class SystemMonitor:
    """Monitors system and computer status."""
    
    def __init__(self, update_interval: int = 30):
        self.update_interval = update_interval  # seconds
        self.computers: Dict[int, ComputerStatus] = {}
        self.is_monitoring = False
        self.monitor_thread: Optional[threading.Thread] = None
        self.callbacks: List[Callable[[Dict[int, ComputerStatus]], None]] = []
        self.logger = logging.getLogger(__name__)
    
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
    
    def add_computer(self, id_: int, name: str, ip_address: str,
                    mac_address: str) -> ComputerStatus:
        """Add a computer to monitor."""
        computer = ComputerStatus(
            id=id_,
            name=name,
            ip_address=ip_address,
            mac_address=mac_address,
            status='offline',
            last_update=datetime.now()
        )
        self.computers[id_] = computer
        return computer
    
    def update_computer_status(self, computer_id: int,
                             status: str, metrics: Dict = None) -> None:
        """Update computer status and metrics."""
        if computer_id in self.computers:
            computer = self.computers[computer_id]
            computer.status = status
            computer.metrics = metrics
            computer.last_update = datetime.now()
            
            # Notify callbacks
            for callback in self.callbacks:
                try:
                    callback(self.computers)
                except Exception as e:
                    self.logger.error(f"Error in monitoring callback: {e}")
    
    def get_computer_status(self, computer_id: int) -> Optional[ComputerStatus]:
        """Get status of a specific computer."""
        return self.computers.get(computer_id)
    
    def get_all_computers(self) -> Dict[int, ComputerStatus]:
        """Get status of all computers."""
        return self.computers
    
    def get_available_computers(self) -> List[ComputerStatus]:
        """Get list of available computers."""
        return [c for c in self.computers.values() 
                if c.status == 'available']
    
    def add_callback(self, callback: Callable[[Dict[int, ComputerStatus]], None]) -> None:
        """Add callback for status updates."""
        self.callbacks.append(callback)
    
    def _monitor_loop(self) -> None:
        """Main monitoring loop."""
        while self.is_monitoring:
            try:
                self._check_computers()
                time.sleep(self.update_interval)
            except Exception as e:
                self.logger.error(f"Error in monitoring loop: {e}")
                time.sleep(self.update_interval)
    
    def _check_computers(self) -> None:
        """Check status of all computers."""
        for computer in self.computers.values():
            try:
                # Ping computer
                response = self._ping_computer(computer.ip_address)
                
                if response:
                    # Get system metrics if computer is online
                    metrics = self._get_computer_metrics(computer.ip_address)
                    status = 'available'
                else:
                    metrics = None
                    status = 'offline'
                
                self.update_computer_status(computer.id, status, metrics)
                
            except Exception as e:
                self.logger.error(
                    f"Error checking computer {computer.id}: {e}"
                )
    
    def _ping_computer(self, ip_address: str) -> bool:
        """Ping computer to check if it's online."""
        # Implement actual ping logic here
        # For now, return True for demonstration
        return True
    
    def _get_computer_metrics(self, ip_address: str) -> Dict:
        """Get system metrics from computer."""
        # Implement actual metric collection logic here
        # For now, return sample metrics
        return {
            'cpu_percent': 30,
            'memory_percent': 45,
            'disk_usage': 60,
            'network_sent': 1024,
            'network_received': 2048
        }
