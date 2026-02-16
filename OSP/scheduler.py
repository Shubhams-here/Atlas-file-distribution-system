import heapq
from typing import List, Dict, Tuple
import json

class Process:
    def __init__(self, pid: str, arrival_time: int, burst_time: int, priority: int = 0):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.priority = priority
        self.status = "New"
        self.start_time = -1
        self.end_time = -1

class AdvancedScheduler:
    def __init__(self):
        self.processes: List[Process] = []
        self.gantt_chart: List[Dict] = []

    def add_process(self, process: Process):
        self.processes.append(process)

    def round_robin(self, time_quantum: int = 2):
        if not self.processes:
            return

        # Sort processes by arrival time
        self.processes.sort(key=lambda x: x.arrival_time)
        
        # Initialize variables
        current_time = 0
        ready_queue = []
        process_index = 0
        n = len(self.processes)

        while True:
            # Add arrived processes to ready queue
            while process_index < n and self.processes[process_index].arrival_time <= current_time:
                ready_queue.append(self.processes[process_index])
                process_index += 1

            if not ready_queue:
                if process_index < n:
                    current_time = self.processes[process_index].arrival_time
                    continue
                else:
                    break

            # Get next process from ready queue
            current_process = ready_queue.pop(0)

            # Update process status
            if current_process.start_time == -1:
                current_process.start_time = current_time
            current_process.status = "Running"

            # Calculate execution time
            execution_time = min(time_quantum, current_process.remaining_time)
            current_process.remaining_time -= execution_time
            current_time += execution_time

            # Add to Gantt chart
            self.gantt_chart.append({
                'pid': current_process.pid,
                'start': current_time - execution_time,
                'end': current_time
            })

            # Check if process is completed
            if current_process.remaining_time == 0:
                current_process.status = "Completed"
                current_process.end_time = current_time
            else:
                current_process.status = "Ready"
                ready_queue.append(current_process)

    def priority_scheduling(self):
        if not self.processes:
            return

        # Sort processes by arrival time
        self.processes.sort(key=lambda x: x.arrival_time)
        
        # Initialize variables
        current_time = 0
        ready_queue = []
        process_index = 0
        n = len(self.processes)

        while True:
            # Add arrived processes to ready queue
            while process_index < n and self.processes[process_index].arrival_time <= current_time:
                ready_queue.append(self.processes[process_index])
                process_index += 1

            if not ready_queue:
                if process_index < n:
                    current_time = self.processes[process_index].arrival_time
                    continue
                else:
                    break

            # Sort ready queue by priority (lower number = higher priority)
            ready_queue.sort(key=lambda x: x.priority)

            # Get highest priority process
            current_process = ready_queue.pop(0)

            # Update process status
            if current_process.start_time == -1:
                current_process.start_time = current_time
            current_process.status = "Running"

            # Execute process
            current_time += current_process.burst_time
            current_process.status = "Completed"
            current_process.end_time = current_time

            # Add to Gantt chart
            self.gantt_chart.append({
                'pid': current_process.pid,
                'start': current_process.start_time,
                'end': current_time
            })

    def get_gantt_chart(self) -> List[Dict]:
        return self.gantt_chart

    def get_processes(self) -> List[Dict]:
        return [{
            'pid': p.pid,
            'arrival_time': p.arrival_time,
            'burst_time': p.burst_time,
            'priority': p.priority,
            'status': p.status,
            'start_time': p.start_time,
            'end_time': p.end_time
        } for p in self.processes]

def process_scheduling(data: Dict) -> Dict:
    scheduler = AdvancedScheduler()
    
    # Create process
    process = Process(
        pid=data['pid'],
        arrival_time=int(data['arrival_time']),
        burst_time=int(data['burst_time']),
        priority=int(data.get('priority', 0))
    )
    
    scheduler.add_process(process)
    
    # Apply scheduling algorithm
    algorithm = data.get('algorithm', 'fcfs')
    if algorithm == 'round_robin':
        scheduler.round_robin()
    elif algorithm == 'priority':
        scheduler.priority_scheduling()
    
    return {
        'success': True,
        'gantt_chart': scheduler.get_gantt_chart(),
        'processes': scheduler.get_processes()
    }

if __name__ == '__main__':
    # Example usage
    test_data = {
        'pid': 'P1',
        'arrival_time': 0,
        'burst_time': 6,
        'priority': 1,
        'algorithm': 'round_robin'
    }
    
    result = process_scheduling(test_data)
    print(json.dumps(result, indent=2)) 