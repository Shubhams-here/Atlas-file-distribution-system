<?php
header('Content-Type: application/json');

function executePythonScheduler($data) {
    // Create a temporary file to store the input data
    $tempFile = tempnam(sys_get_temp_dir(), 'scheduler_');
    file_put_contents($tempFile, json_encode($data));

    // Execute the Python script with the input data
    $command = "python scheduler.py " . escapeshellarg($tempFile);
    $output = shell_exec($command);

    // Clean up the temporary file
    unlink($tempFile);

    // Parse and return the output
    return json_decode($output, true);
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $data = [
        'pid' => $_POST['pid'],
        'arrival_time' => (int)$_POST['arrival_time'],
        'burst_time' => (int)$_POST['burst_time'],
        'priority' => isset($_POST['priority']) ? (int)$_POST['priority'] : 0,
        'algorithm' => $_POST['algorithm']
    ];

    $result = executePythonScheduler($data);
    echo json_encode($result);
}
?> 