document.addEventListener('DOMContentLoaded', function() {
    // DOM Elements
    const processForm = document.getElementById('processForm');
    const algorithmSelect = document.getElementById('algorithm');
    const algorithmDescription = document.getElementById('algorithmDescription');
    const quantumContainer = document.getElementById('quantumContainer');
    const processTableBody = document.getElementById('processTableBody');
    const runSchedulerBtn = document.getElementById('runScheduler');
    const ganttChart = document.getElementById('ganttChart');
    const metricsTableBody = document.getElementById('metricsTableBody');
    const recommendationContainer = document.getElementById('recommendationContainer');
    const recommendationText = document.getElementById('recommendationText');
    
    // Store processes
    let processes = [];
    
    // Algorithm descriptions
    const algorithmDescriptions = {
        'fcfs': 'FCFS: Processes are executed in the order they arrive.',
        'sjf': 'SJF: Process with the shortest burst time is executed first.',
        'priority': 'Priority: Process with highest priority (lower number) is executed first.',
        'round_robin': 'Round Robin: Processes are executed in time slices in a circular manner.'
    };

    // Update algorithm description when selection changes
    algorithmSelect.addEventListener('change', function() {
        algorithmDescription.textContent = algorithmDescriptions[this.value];
        
        // Show/hide quantum input for Round Robin
        if (this.value === 'round_robin') {
            quantumContainer.classList.remove('hidden');
        } else {
            quantumContainer.classList.add('hidden');
        }
    });

    // Handle process form submission
    processForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const formData = new FormData(processForm);
        const process = {
            pid: formData.get('pid'),
            arrival_time: parseInt(formData.get('arrival_time')),
            burst_time: parseInt(formData.get('burst_time')),
            priority: parseInt(formData.get('priority')) || 0
        };
        
        // Validate process data
        if (!process.pid || process.arrival_time < 0 || process.burst_time <= 0) {
            alert('Please fill in all required fields with valid values.');
            return;
        }
        
        // Check for duplicate PID
        if (processes.some(p => p.pid === process.pid)) {
            alert('Process ID must be unique.');
            return;
        }
        
        // Add process to array
        processes.push(process);
        
        // Update process table
        updateProcessTable();
        
        // Reset form
        processForm.reset();
        
        // Show recommendation if we have enough processes
        if (processes.length >= 2) {
            showAlgorithmRecommendation();
        }
    });

    // Handle run scheduler button click
    runSchedulerBtn.addEventListener('click', async function() {
        if (processes.length === 0) {
            alert('Please add at least one process first.');
            return;
        }

        try {
            const algorithm = algorithmSelect.value;
            const quantum = algorithm === 'round_robin' ? 
                parseInt(document.getElementById('quantum').value) || 2 : 0;
            
            const requestData = {
                processes: processes,
                algorithm: algorithm,
                quantum: quantum
            };
            
            console.log('Sending request:', requestData);
            
            const response = await fetch('api/schedule', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(requestData)
            });
            
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            
            const data = await response.json();
            console.log('Received response:', data);
            
            if (data.success) {
                updateGanttChart(data.gantt_chart);
                updateMetrics(data.metrics, data.processes);
            } else {
                throw new Error(data.error || 'Unknown error occurred');
            }
        } catch (error) {
            console.error('Error:', error);
            alert('An error occurred while scheduling processes: ' + error.message);
        }
    });

    function updateProcessTable() {
        processTableBody.innerHTML = '';
        
        processes.forEach((process, index) => {
            const row = document.createElement('tr');
            
            const cells = [
                process.pid,
                process.arrival_time,
                process.burst_time,
                process.priority,
                createActionButton(index)
            ];
            
            cells.forEach(cell => {
                const td = document.createElement('td');
                if (typeof cell === 'string' || typeof cell === 'number') {
                    td.className = 'px-6 py-4 whitespace-nowrap text-sm text-gray-500';
                    td.textContent = cell;
                } else {
                    td.className = 'px-6 py-4 whitespace-nowrap text-sm';
                    td.appendChild(cell);
                }
                row.appendChild(td);
            });
            
            processTableBody.appendChild(row);
        });
    }

    function createActionButton(index) {
        const button = document.createElement('button');
        button.className = 'text-red-600 hover:text-red-900';
        button.innerHTML = `
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
            </svg>
        `;
        button.addEventListener('click', () => {
            processes.splice(index, 1);
            updateProcessTable();
            
            // Hide recommendation if we have fewer than 2 processes
            if (processes.length < 2) {
                recommendationContainer.classList.add('hidden');
            } else {
                showAlgorithmRecommendation();
            }
        });
        return button;
    }

    function updateGanttChart(ganttData) {
        ganttChart.innerHTML = '';

        if (!ganttData || ganttData.length === 0) {
            ganttChart.innerHTML = '<div class="flex items-center justify-center h-full text-gray-500">No data to display</div>';
            return;
        }

        const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
        svg.setAttribute('width', '100%');
        svg.setAttribute('height', '100%');
        
        const width = ganttChart.clientWidth;
        const height = ganttChart.clientHeight;
        const padding = 40;
        
        // Find time range
        const maxTime = Math.max(...ganttData.map(item => item.end));
        const timeScale = (width - 2 * padding) / maxTime;

        // Create time axis
        const timeAxis = document.createElementNS('http://www.w3.org/2000/svg', 'g');
        for (let i = 0; i <= maxTime; i++) {
            const x = padding + i * timeScale;
            
            // Grid line
            const gridLine = document.createElementNS('http://www.w3.org/2000/svg', 'line');
            gridLine.setAttribute('x1', x);
            gridLine.setAttribute('y1', padding);
            gridLine.setAttribute('x2', x);
            gridLine.setAttribute('y2', height - padding);
            gridLine.setAttribute('stroke', '#e5e7eb');
            gridLine.setAttribute('stroke-dasharray', '2,2');
            timeAxis.appendChild(gridLine);
            
            // Tick mark
            const tick = document.createElementNS('http://www.w3.org/2000/svg', 'line');
            tick.setAttribute('x1', x);
            tick.setAttribute('y1', height - padding);
            tick.setAttribute('x2', x);
            tick.setAttribute('y2', height - padding + 5);
            tick.setAttribute('stroke', '#000');
            timeAxis.appendChild(tick);

            // Time label
            const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            text.setAttribute('x', x);
            text.setAttribute('y', height - padding + 20);
            text.setAttribute('text-anchor', 'middle');
            text.setAttribute('class', 'text-xs');
            text.textContent = i;
            timeAxis.appendChild(text);
        }
        svg.appendChild(timeAxis);

        // Create process bars
        ganttData.forEach((item, index) => {
            const barHeight = 30;
            const y = padding + index * (barHeight + 10);
            
            // Process label
            const label = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            label.setAttribute('x', padding - 5);
            label.setAttribute('y', y + barHeight / 2);
            label.setAttribute('text-anchor', 'end');
            label.setAttribute('dominant-baseline', 'middle');
            label.setAttribute('class', 'text-sm');
            label.textContent = item.pid;
            svg.appendChild(label);
            
            // Process bar
            const bar = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
            const x = padding + item.start * timeScale;
            const width = (item.end - item.start) * timeScale;
            
            bar.setAttribute('x', x);
            bar.setAttribute('y', y);
            bar.setAttribute('width', width);
            bar.setAttribute('height', barHeight);
            bar.setAttribute('rx', '4');
            bar.setAttribute('fill', getProcessColor(item.pid));
            
            // Bar label
            const barLabel = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            barLabel.setAttribute('x', x + width / 2);
            barLabel.setAttribute('y', y + barHeight / 2);
            barLabel.setAttribute('text-anchor', 'middle');
            barLabel.setAttribute('dominant-baseline', 'middle');
            barLabel.setAttribute('fill', 'white');
            barLabel.setAttribute('class', 'text-sm font-medium');
            barLabel.textContent = item.end - item.start;
            
            svg.appendChild(bar);
            svg.appendChild(barLabel);
        });
        
        ganttChart.appendChild(svg);
    }

    function getProcessColor(processId) {
        const colors = [
            '#4F46E5', // indigo-600
            '#059669', // emerald-600
            '#DC2626', // red-600
            '#D97706', // amber-600
            '#7C3AED', // violet-600
            '#2563EB', // blue-600
            '#DB2777', // pink-600
        ];
        
        // Generate a consistent index based on the process ID
        const numericId = parseInt(processId.replace(/\D/g, ''));
        return colors[numericId % colors.length];
    }

    function updateMetrics(metrics, processDetails) {
        // Update summary metrics
        document.getElementById('cpuUtilization').textContent = `${(metrics.cpu_utilization * 100).toFixed(1)}%`;
        document.getElementById('avgWaitingTime').textContent = metrics.avg_waiting_time.toFixed(2);
        document.getElementById('avgTurnaroundTime').textContent = metrics.avg_turnaround_time.toFixed(2);
        document.getElementById('avgResponseTime').textContent = metrics.avg_response_time.toFixed(2);
        
        // Update detailed metrics table
        metricsTableBody.innerHTML = '';
        
        processDetails.forEach(process => {
            const row = document.createElement('tr');
            
            const cells = [
                process.pid,
                process.waiting_time.toFixed(2),
                process.turnaround_time.toFixed(2),
                process.response_time.toFixed(2)
            ];
            
            cells.forEach(cell => {
                const td = document.createElement('td');
                td.className = 'px-6 py-4 whitespace-nowrap text-sm text-gray-500';
                td.textContent = cell;
                row.appendChild(td);
            });
            
            metricsTableBody.appendChild(row);
        });
    }

    function showAlgorithmRecommendation() {
        if (processes.length < 2) {
            recommendationContainer.classList.add('hidden');
            return;
        }
        
        // Analyze process characteristics
        const hasVaryingBurstTimes = processes.some(p => p.burst_time !== processes[0].burst_time);
        const hasVaryingPriorities = processes.some(p => p.priority !== processes[0].priority);
        const hasVaryingArrivalTimes = processes.some(p => p.arrival_time !== processes[0].arrival_time);
        const hasShortBurstTimes = processes.every(p => p.burst_time <= 5);
        const hasLongBurstTimes = processes.every(p => p.burst_time > 10);
        
        let recommendation = '';
        let algorithm = '';
        
        if (hasVaryingPriorities) {
            recommendation = 'Your processes have different priorities. Priority Scheduling would be most effective to ensure high-priority processes are executed first.';
            algorithm = 'priority';
        } else if (hasVaryingBurstTimes && hasShortBurstTimes) {
            recommendation = 'Your processes have varying but short burst times. Shortest Job First (SJF) would minimize average waiting time.';
            algorithm = 'sjf';
        } else if (hasVaryingBurstTimes && hasLongBurstTimes) {
            recommendation = 'Your processes have varying and long burst times. Round Robin would ensure fair execution and prevent starvation.';
            algorithm = 'round_robin';
        } else if (hasVaryingArrivalTimes) {
            recommendation = 'Your processes have different arrival times. First Come First Serve (FCFS) would be appropriate to maintain the order of arrival.';
            algorithm = 'fcfs';
        } else {
            recommendation = 'Your processes have similar characteristics. Any algorithm would work well, but FCFS is the simplest.';
            algorithm = 'fcfs';
        }
        
        recommendationText.textContent = recommendation;
        recommendationContainer.classList.remove('hidden');
        
        // Set the recommended algorithm in the dropdown
        algorithmSelect.value = algorithm;
        algorithmDescription.textContent = algorithmDescriptions[algorithm];
        
        // Show/hide quantum input for Round Robin
        if (algorithm === 'round_robin') {
            quantumContainer.classList.remove('hidden');
        } else {
            quantumContainer.classList.add('hidden');
        }
    }
}); 