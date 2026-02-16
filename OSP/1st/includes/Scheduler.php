<?php

class Scheduler {
    private $queues;
    private $currentTime;
    private $processes;
    private $completedProcesses;
    private $ganttChart;
    private $metrics;
    private $agingFactor;

    public function __construct() {
        $this->queues = [
            'realtime' => new Queue('realtime', 'REAL_TIME', Queue::ALGORITHM_PRIORITY, 3),
            'interactive' => new Queue('interactive', 'INTERACTIVE', Queue::ALGORITHM_ROUND_ROBIN, 2, 4),
            'batch' => new Queue('batch', 'BATCH', Queue::ALGORITHM_FCFS, 1)
        ];
        
        $this->currentTime = 0;
        $this->processes = [];
        $this->completedProcesses = [];
        $this->ganttChart = [];
        $this->metrics = [
            'cpu_utilization' => 0,
            'avg_turnaround_time' => 0,
            'avg_waiting_time' => 0,
            'avg_response_time' => 0
        ];
        $this->agingFactor = 1;
    }

    public function addProcess(Process $process) {
        $this->processes[] = $process;
        $this->assignProcessToQueue($process);
    }

    private function assignProcessToQueue(Process $process) {
        // For priority scheduling, all processes go to the realtime queue
        // and are sorted by priority
        $this->queues['realtime']->addProcess($process);
    }

    public function run() {
        while (!$this->isSimulationComplete()) {
            $this->checkNewArrivals();
            $this->applyAging();
            
            $executed = false;
            
            // Always check realtime queue first for priority scheduling
            if (!$this->queues['realtime']->isEmpty()) {
                $result = $this->queues['realtime']->executeProcess($this->currentTime);
                if ($result) {
                    $this->updateGanttChart($result['process'], $result['executionTime']);
                    if ($result['process']->isCompleted()) {
                        $this->completedProcesses[] = $result['process'];
                    }
                    $this->currentTime += $result['executionTime'];
                    $executed = true;
                }
            }
            
            // Only check other queues if realtime queue is empty
            if (!$executed) {
                foreach ($this->queues as $queueName => $queue) {
                    if ($queueName !== 'realtime' && !$queue->isEmpty()) {
                        $result = $queue->executeProcess($this->currentTime);
                        if ($result) {
                            $this->updateGanttChart($result['process'], $result['executionTime']);
                            if ($result['process']->isCompleted()) {
                                $this->completedProcesses[] = $result['process'];
                            } else {
                                $this->checkProcessBehavior($result['process']);
                            }
                            $this->currentTime += $result['executionTime'];
                            $executed = true;
                            break;
                        }
                    }
                }
            }

            if (!$executed) {
                $this->currentTime++;
                $this->updateGanttChart(null, 1);
            }
        }

        $this->calculateMetrics();
    }

    private function checkNewArrivals() {
        foreach ($this->processes as $process) {
            if ($process->getState() === Process::STATE_NEW && 
                $process->getArrivalTime() <= $this->currentTime) {
                $process->setState(Process::STATE_READY);
                $this->assignProcessToQueue($process);
            }
        }
    }

    private function applyAging() {
        foreach ($this->queues as $queue) {
            $queue->ageProcesses($this->agingFactor);
        }
    }

    private function checkProcessBehavior(Process $process) {
        if ($process->isIOBound()) {
            if ($process->getCurrentQueue() === 'batch') {
                $this->queues['batch']->removeProcess($process);
                $this->queues['interactive']->addProcess($process);
            }
        } else {
            if ($process->getCurrentQueue() === 'interactive') {
                $this->queues['interactive']->removeProcess($process);
                $this->queues['batch']->addProcess($process);
            }
        }
    }

    private function updateGanttChart(Process $process = null, $duration) {
        $this->ganttChart[] = [
            'start_time' => $this->currentTime,
            'end_time' => $this->currentTime + $duration,
            'process' => $process ? $process->getPid() : 'IDLE',
            'queue' => $process ? $process->getCurrentQueue() : null
        ];
    }

    private function calculateMetrics() {
        $totalTime = $this->currentTime;
        $busyTime = 0;
        $idleTime = 0;
        $totalTurnaround = 0;
        $totalWaiting = 0;
        $totalResponse = 0;

        // Calculate busy time from completed processes
        foreach ($this->completedProcesses as $process) {
            $busyTime += $process->getBurstTime();
            $totalTurnaround += $process->getTurnaroundTime();
            $totalWaiting += $process->getWaitingTime();
            $totalResponse += $process->getResponseTime();
        }

        // Calculate idle time from gantt chart
        $lastEndTime = 0;
        foreach ($this->ganttChart as $entry) {
            if ($entry['process'] === 'IDLE') {
                $idleTime += $entry['end_time'] - $entry['start_time'];
            }
            $lastEndTime = max($lastEndTime, $entry['end_time']);
        }

        $processCount = count($this->completedProcesses);
        $this->metrics = [
            'cpu_utilization' => $totalTime > 0 ? (($totalTime - $idleTime) / $totalTime) * 100 : 0,
            'avg_turnaround_time' => $processCount > 0 ? $totalTurnaround / $processCount : 0,
            'avg_waiting_time' => $processCount > 0 ? $totalWaiting / $processCount : 0,
            'avg_response_time' => $processCount > 0 ? $totalResponse / $processCount : 0
        ];
    }

    private function isSimulationComplete() {
        return count($this->completedProcesses) === count($this->processes);
    }

    public function getGanttChart() { return $this->ganttChart; }
    public function getMetrics() { return $this->metrics; }
    public function getCompletedProcesses() { return $this->completedProcesses; }
    public function getCurrentTime() { return $this->currentTime; }

    public function toArray() {
        return [
            'current_time' => $this->currentTime,
            'metrics' => $this->metrics,
            'gantt_chart' => $this->ganttChart,
            'queues' => array_map(function($queue) {
                return $queue->toArray();
            }, $this->queues),
            'completed_processes' => array_map(function($process) {
                return $process->toArray();
            }, $this->completedProcesses)
        ];
    }
}