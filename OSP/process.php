<?php
header('Content-Type: application/json');

class Process {
    public $pid;
    public $arrival_time;
    public $burst_time;
    public $priority;
    public $remaining_time;
    public $waiting_time;
    public $turnaround_time;
    public $status;
    public $start_time;
    public $end_time;

    public function __construct($pid, $arrival_time, $burst_time, $priority = 0) {
        $this->pid = $pid;
        $this->arrival_time = $arrival_time;
        $this->burst_time = $burst_time;
        $this->remaining_time = $burst_time;
        $this->priority = $priority;
        $this->waiting_time = 0;
        $this->turnaround_time = 0;
        $this->status = "New";
        $this->start_time = -1;
        $this->end_time = -1;
    }
}

class Scheduler {
    private $processes = [];
    private $gantt_chart = [];
    private $total_time = 0;
    private $idle_time = 0;

    public function addProcess($process) {
        $this->processes[] = $process;
    }

    public function FCFS() {
        usort($this->processes, function($a, $b) {
            return $a->arrival_time - $b->arrival_time;
        });

        $current_time = 0;
        foreach ($this->processes as $process) {
            if ($current_time < $process->arrival_time) {
                $this->idle_time += $process->arrival_time - $current_time;
                $current_time = $process->arrival_time;
            }
            
            $process->start_time = $current_time;
            $process->waiting_time = $current_time - $process->arrival_time;
            $process->status = "Running";
            
            $current_time += $process->burst_time;
            
            $process->end_time = $current_time;
            $process->turnaround_time = $process->end_time - $process->arrival_time;
            $process->status = "Completed";
            
            $this->gantt_chart[] = [
                'pid' => $process->pid,
                'start' => $process->start_time,
                'end' => $process->end_time
            ];
        }
        $this->total_time = $current_time;
    }

    public function SJF() {
        $current_time = 0;
        $completed = 0;
        $n = count($this->processes);
        $prev_time = 0;

        while ($completed != $n) {
            $min_burst = PHP_INT_MAX;
            $min_idx = -1;

            for ($i = 0; $i < $n; $i++) {
                if ($this->processes[$i]->arrival_time <= $current_time && 
                    $this->processes[$i]->status == "New" && 
                    $this->processes[$i]->burst_time < $min_burst) {
                    $min_burst = $this->processes[$i]->burst_time;
                    $min_idx = $i;
                }
            }

            if ($min_idx == -1) {
                $current_time++;
                $this->idle_time++;
                continue;
            }

            $process = $this->processes[$min_idx];
            $process->start_time = $current_time;
            $process->waiting_time = $current_time - $process->arrival_time;
            $process->status = "Running";
            
            $current_time += $process->burst_time;
            
            $process->end_time = $current_time;
            $process->turnaround_time = $process->end_time - $process->arrival_time;
            $process->status = "Completed";
            
            $this->gantt_chart[] = [
                'pid' => $process->pid,
                'start' => $process->start_time,
                'end' => $process->end_time
            ];
            
            $completed++;
        }
        $this->total_time = $current_time;
    }

    public function Priority() {
        $current_time = 0;
        $completed = 0;
        $n = count($this->processes);

        while ($completed != $n) {
            $highest_priority = PHP_INT_MAX;
            $selected_idx = -1;

            for ($i = 0; $i < $n; $i++) {
                if ($this->processes[$i]->arrival_time <= $current_time && 
                    $this->processes[$i]->status == "New" && 
                    $this->processes[$i]->priority < $highest_priority) {
                    $highest_priority = $this->processes[$i]->priority;
                    $selected_idx = $i;
                }
            }

            if ($selected_idx == -1) {
                $current_time++;
                $this->idle_time++;
                continue;
            }

            $process = $this->processes[$selected_idx];
            $process->start_time = $current_time;
            $process->waiting_time = $current_time - $process->arrival_time;
            $process->status = "Running";
            
            $current_time += $process->burst_time;
            
            $process->end_time = $current_time;
            $process->turnaround_time = $process->end_time - $process->arrival_time;
            $process->status = "Completed";
            
            $this->gantt_chart[] = [
                'pid' => $process->pid,
                'start' => $process->start_time,
                'end' => $process->end_time
            ];
            
            $completed++;
        }
        $this->total_time = $current_time;
    }

    public function RoundRobin($quantum = 2) {
        if (empty($this->processes)) return;

        $current_time = 0;
        $completed = 0;
        $n = count($this->processes);
        $queue = [];
        $process_index = 0;

        while ($completed < $n) {
            // Add newly arrived processes to queue
            while ($process_index < $n && 
                   $this->processes[$process_index]->arrival_time <= $current_time) {
                array_push($queue, $process_index);
                $process_index++;
            }

            // If queue is empty, move time to next process arrival
            if (empty($queue)) {
                if ($process_index < $n) {
                    $current_time = $this->processes[$process_index]->arrival_time;
                    $this->idle_time += $current_time - $prev_time;
                    continue;
                }
                break;
            }

            // Get next process from queue
            $current_process_index = array_shift($queue);
            $process = $this->processes[$current_process_index];

            // If first time running
            if ($process->start_time == -1) {
                $process->start_time = $current_time;
                $process->waiting_time = $current_time - $process->arrival_time;
            }

            $execution_time = min($quantum, $process->remaining_time);
            $process->remaining_time -= $execution_time;
            $current_time += $execution_time;

            // Add to Gantt chart
            $this->gantt_chart[] = [
                'pid' => $process->pid,
                'start' => $current_time - $execution_time,
                'end' => $current_time
            ];

            // Check if process is completed
            if ($process->remaining_time == 0) {
                $process->end_time = $current_time;
                $process->turnaround_time = $process->end_time - $process->arrival_time;
                $process->status = "Completed";
                $completed++;
            } else {
                // Add back to queue if there's remaining time
                while ($process_index < $n && 
                       $this->processes[$process_index]->arrival_time <= $current_time) {
                    array_push($queue, $process_index);
                    $process_index++;
                }
                array_push($queue, $current_process_index);
            }
        }
        $this->total_time = $current_time;
    }

    public function getMetrics() {
        $total_waiting_time = 0;
        $total_turnaround_time = 0;
        
        foreach ($this->processes as $process) {
            $total_waiting_time += $process->waiting_time;
            $total_turnaround_time += $process->turnaround_time;
        }
        
        $n = count($this->processes);
        return [
            'avg_waiting_time' => $n > 0 ? $total_waiting_time / $n : 0,
            'avg_turnaround_time' => $n > 0 ? $total_turnaround_time / $n : 0,
            'cpu_utilization' => $this->total_time > 0 ? 
                ($this->total_time - $this->idle_time) / $this->total_time : 0
        ];
    }

    public function getGanttChart() {
        return $this->gantt_chart;
    }
}

// Handle incoming request
$input = json_decode(file_get_contents('php://input'), true);

if ($_SERVER['REQUEST_METHOD'] === 'POST' && !empty($input['processes'])) {
    $scheduler = new Scheduler();
    
    // Add all processes
    foreach ($input['processes'] as $p) {
        $process = new Process(
            $p['pid'],
            (int)$p['arrival_time'],
            (int)$p['burst_time'],
            (int)$p['priority']
        );
        $scheduler->addProcess($process);
    }
    
    // Apply scheduling algorithm
    switch ($input['algorithm']) {
        case 'fcfs':
            $scheduler->FCFS();
            break;
        case 'sjf':
            $scheduler->SJF();
            break;
        case 'priority':
            $scheduler->Priority();
            break;
        case 'round_robin':
            $scheduler->RoundRobin();
            break;
    }
    
    echo json_encode([
        'success' => true,
        'gantt_chart' => $scheduler->getGanttChart(),
        'metrics' => $scheduler->getMetrics()
    ]);
} else {
    echo json_encode([
        'success' => false,
        'error' => 'Invalid request'
    ]);
}
?> 