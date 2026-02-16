# Smart CPU Scheduler

A modern web application for visualizing and analyzing CPU scheduling algorithms.

## Features

- **Process Input Interface**: Add processes with details like Process ID, Arrival Time, Burst Time, and Priority
- **Multiple Scheduling Algorithms**: Support for FCFS, SJF, Priority, and Round Robin scheduling
- **Gantt Chart Visualization**: Visual representation of process execution
- **Performance Metrics**: Detailed metrics including CPU utilization, waiting time, turnaround time, and response time
- **Smart Recommendations**: Algorithm recommendations based on process characteristics
- **Responsive Design**: Works on both desktop and mobile devices

## Technologies Used

- **Frontend**: HTML, Tailwind CSS, JavaScript
- **Backend**: Python, FastAPI
- **Visualization**: SVG-based Gantt chart

## Installation

1. Clone the repository:
   ```
   git clone https://github.com/yourusername/smart-cpu-scheduler.git
   cd smart-cpu-scheduler
   ```

2. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the Application

1. Start the FastAPI server:
   ```
   python app.py
   ```

2. Open your browser and navigate to:
   ```
   http://localhost:8000
   ```

## Usage

1. **Add Processes**:
   - Enter process details in the form
   - Click "Add Process" to add it to the list
   - Repeat for all processes

2. **Select Algorithm**:
   - Choose a scheduling algorithm from the dropdown
   - For Round Robin, set the time quantum

3. **Run Simulation**:
   - Click "Run Scheduler" to execute the simulation
   - View the Gantt chart and performance metrics

4. **View Recommendations**:
   - The application will suggest the best algorithm based on your process characteristics

## API Endpoints

- `POST /api/schedule`: Schedule processes using the specified algorithm
  - Request body: List of processes, algorithm, and quantum (optional)
  - Response: Gantt chart data, process details, and performance metrics

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request 