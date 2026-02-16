from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn
import heapq
from collections import deque

app = FastAPI(title="Smart CPU Scheduler API")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/", StaticFiles(directory=".", html=True), name="static")

# Models
class Process(BaseModel):
    pid: str
    arrival_time: int
    burst_time: int
    priority: int = 0

class SchedulingRequest(BaseModel):
    processes: List[Process]
    algorithm: str
    quantum: Optional[int] = 2

class ProcessResult(BaseModel):
    pid: str
    arrival_time: int
    burst_time: int
    priority: int
    waiting_time: float
    turnaround_time: float
    response_time: float
    start_time: int
    end_time: int

class GanttItem(BaseModel):
    pid: str
    start: int
    end: int

class Metrics(BaseModel):
    avg_waiting_time: float
    avg_turnaround_time: float
    avg_response_time: float
    cpu_utilization: float

class SchedulingResponse(BaseModel):
    success: bool
    gantt_chart: List[GanttItem]
    processes: List[ProcessResult]
    metrics: Metrics
    error: Optional[str] = None

# Scheduling Algorithms
class Scheduler:
    def __init__(self, processes: List[Process]):
        self.processes = processes
        self.gantt_chart = []
        self.total_time = 0
        self.idle_time = 0
        self.process_results = []

    def fcfs(self):
        # Sort processes by arrival time
        sorted_processes = sorted(self.processes, key=lambda p: p.arrival_time)
        
        current_time = 0
        for process in sorted_processes:
            # If process arrives after current time, add idle time
            if current_time < process.arrival_time:
                self.idle_time += process.arrival_time - current_time
                current_time = process.arrival_time
            
            # Process starts execution
            start_time = current_time
            waiting_time = start_time - process.arrival_time
            response_time = waiting_time  # For FCFS, response time = waiting time
            
            # Process completes execution
            current_time += process.burst_time
            end_time = current_time
            turnaround_time = end_time - process.arrival_time
            
            # Add to Gantt chart
            self.gantt_chart.append({
                "pid": process.pid,
                "start": start_time,
                "end": end_time
            })
            
            # Store process result
            self.process_results.append({
                "pid": process.pid,
                "arrival_time": process.arrival_time,
                "burst_time": process.burst_time,
                "priority": process.priority,
                "waiting_time": waiting_time,
                "turnaround_time": turnaround_time,
                "response_time": response_time,
                "start_time": start_time,
                "end_time": end_time
            })
        
        self.total_time = current_time

    def sjf(self):
        # Sort processes by arrival time
        sorted_processes = sorted(self.processes, key=lambda p: p.arrival_time)
        
        current_time = 0
        completed = 0
        n = len(sorted_processes)
        
        # Create a priority queue for ready processes
        ready_queue = []
        
        while completed < n:
            # Add newly arrived processes to ready queue
            while sorted_processes and sorted_processes[0].arrival_time <= current_time:
                process = sorted_processes.pop(0)
                heapq.heappush(ready_queue, (process.burst_time, process))
            
            # If ready queue is empty, move time to next process arrival
            if not ready_queue:
                if sorted_processes:
                    current_time = sorted_processes[0].arrival_time
                    continue
                else:
                    break
            
            # Get process with shortest burst time
            _, process = heapq.heappop(ready_queue)
            
            # Process starts execution
            start_time = current_time
            waiting_time = start_time - process.arrival_time
            response_time = waiting_time  # For SJF, response time = waiting time
            
            # Process completes execution
            current_time += process.burst_time
            end_time = current_time
            turnaround_time = end_time - process.arrival_time
            
            # Add to Gantt chart
            self.gantt_chart.append({
                "pid": process.pid,
                "start": start_time,
                "end": end_time
            })
            
            # Store process result
            self.process_results.append({
                "pid": process.pid,
                "arrival_time": process.arrival_time,
                "burst_time": process.burst_time,
                "priority": process.priority,
                "waiting_time": waiting_time,
                "turnaround_time": turnaround_time,
                "response_time": response_time,
                "start_time": start_time,
                "end_time": end_time
            })
            
            completed += 1
        
        self.total_time = current_time

    def priority(self):
        # Sort processes by arrival time
        sorted_processes = sorted(self.processes, key=lambda p: p.arrival_time)
        
        current_time = 0
        completed = 0
        n = len(sorted_processes)
        
        # Create a priority queue for ready processes
        ready_queue = []
        
        while completed < n:
            # Add newly arrived processes to ready queue
            while sorted_processes and sorted_processes[0].arrival_time <= current_time:
                process = sorted_processes.pop(0)
                heapq.heappush(ready_queue, (process.priority, process))
            
            # If ready queue is empty, move time to next process arrival
            if not ready_queue:
                if sorted_processes:
                    current_time = sorted_processes[0].arrival_time
                    continue
                else:
                    break
            
            # Get process with highest priority (lowest priority number)
            _, process = heapq.heappop(ready_queue)
            
            # Process starts execution
            start_time = current_time
            waiting_time = start_time - process.arrival_time
            response_time = waiting_time  # For priority, response time = waiting time
            
            # Process completes execution
            current_time += process.burst_time
            end_time = current_time
            turnaround_time = end_time - process.arrival_time
            
            # Add to Gantt chart
            self.gantt_chart.append({
                "pid": process.pid,
                "start": start_time,
                "end": end_time
            })
            
            # Store process result
            self.process_results.append({
                "pid": process.pid,
                "arrival_time": process.arrival_time,
                "burst_time": process.burst_time,
                "priority": process.priority,
                "waiting_time": waiting_time,
                "turnaround_time": turnaround_time,
                "response_time": response_time,
                "start_time": start_time,
                "end_time": end_time
            })
            
            completed += 1
        
        self.total_time = current_time

    def round_robin(self, quantum: int):
        # Sort processes by arrival time
        sorted_processes = sorted(self.processes, key=lambda p: p.arrival_time)
        
        current_time = 0
        n = len(sorted_processes)
        
        # Create a queue for ready processes
        ready_queue = deque()
        
        # Initialize process data
        process_data = {}
        for process in sorted_processes:
            process_data[process.pid] = {
                "process": process,
                "remaining_time": process.burst_time,
                "waiting_time": 0,
                "response_time": -1,  # -1 means not yet responded
                "start_time": -1,
                "end_time": -1
            }
        
        # Add first process to ready queue
        if sorted_processes:
            ready_queue.append(sorted_processes[0].pid)
        
        while ready_queue or sorted_processes:
            # Add newly arrived processes to ready queue
            while sorted_processes and sorted_processes[0].arrival_time <= current_time:
                process = sorted_processes.pop(0)
                if process.pid not in ready_queue:
                    ready_queue.append(process.pid)
            
            # If ready queue is empty, move time to next process arrival
            if not ready_queue:
                if sorted_processes:
                    current_time = sorted_processes[0].arrival_time
                    ready_queue.append(sorted_processes[0].pid)
                    continue
                else:
                    break
            
            # Get next process from ready queue
            pid = ready_queue.popleft()
            data = process_data[pid]
            process = data["process"]
            
            # If first time running, set response time
            if data["response_time"] == -1:
                data["response_time"] = current_time - process.arrival_time
            
            # If first time starting, set start time
            if data["start_time"] == -1:
                data["start_time"] = current_time
            
            # Calculate execution time
            execution_time = min(quantum, data["remaining_time"])
            data["remaining_time"] -= execution_time
            
            # Add to Gantt chart
            self.gantt_chart.append({
                "pid": pid,
                "start": current_time,
                "end": current_time + execution_time
            })
            
            # Update current time
            current_time += execution_time
            
            # Check if process is completed
            if data["remaining_time"] == 0:
                data["end_time"] = current_time
                data["waiting_time"] = current_time - process.arrival_time - process.burst_time
                
                # Store process result
                self.process_results.append({
                    "pid": pid,
                    "arrival_time": process.arrival_time,
                    "burst_time": process.burst_time,
                    "priority": process.priority,
                    "waiting_time": data["waiting_time"],
                    "turnaround_time": current_time - process.arrival_time,
                    "response_time": data["response_time"],
                    "start_time": data["start_time"],
                    "end_time": data["end_time"]
                })
            else:
                # Add back to ready queue if there's remaining time
                ready_queue.append(pid)
        
        self.total_time = current_time

    def get_metrics(self):
        n = len(self.process_results)
        if n == 0:
            return {
                "avg_waiting_time": 0,
                "avg_turnaround_time": 0,
                "avg_response_time": 0,
                "cpu_utilization": 0
            }
        
        total_waiting_time = sum(p["waiting_time"] for p in self.process_results)
        total_turnaround_time = sum(p["turnaround_time"] for p in self.process_results)
        total_response_time = sum(p["response_time"] for p in self.process_results)
        
        return {
            "avg_waiting_time": total_waiting_time / n,
            "avg_turnaround_time": total_turnaround_time / n,
            "avg_response_time": total_response_time / n,
            "cpu_utilization": (self.total_time - self.idle_time) / self.total_time if self.total_time > 0 else 0
        }

@app.post("/api/schedule", response_model=SchedulingResponse)
async def schedule_processes(request: SchedulingRequest):
    try:
        scheduler = Scheduler(request.processes)
        
        # Apply scheduling algorithm
        if request.algorithm == "fcfs":
            scheduler.fcfs()
        elif request.algorithm == "sjf":
            scheduler.sjf()
        elif request.algorithm == "priority":
            scheduler.priority()
        elif request.algorithm == "round_robin":
            scheduler.round_robin(request.quantum)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown algorithm: {request.algorithm}")
        
        # Get metrics
        metrics = scheduler.get_metrics()
        
        return {
            "success": True,
            "gantt_chart": scheduler.gantt_chart,
            "processes": scheduler.process_results,
            "metrics": metrics
        }
    except Exception as e:
        return {
            "success": False,
            "gantt_chart": [],
            "processes": [],
            "metrics": {
                "avg_waiting_time": 0,
                "avg_turnaround_time": 0,
                "avg_response_time": 0,
                "cpu_utilization": 0
            },
            "error": str(e)
        }

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True) 