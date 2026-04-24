package com.example.demo.service;

import com.example.demo.model.PipelineExecution;
import com.example.demo.repository.PipelineExecutionRepository;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

@Service
public class PipelineService {

    private final PipelineExecutionRepository repository;

    public PipelineService(PipelineExecutionRepository repository) {
        this.repository = repository;
    }

    @Async
    public void startSimulation(PipelineExecution execution) {
        simulateStage(execution, "BUILDING", "Starting build phase...\nCompiling code...\nBuild successful.\n");
        if (execution.getStatus().equals("FAILED")) return;

        simulateStage(execution, "TESTING", "Starting test phase...\nRunning unit tests...\nTests passed.\n");
        if (execution.getStatus().equals("FAILED")) return;

        simulateStage(execution, "DEPLOYING", "Starting deployment phase...\nDeploying to staging environment...\nDeployment successful.\n");
        if (execution.getStatus().equals("FAILED")) return;

        execution.setStatus("SUCCESS");
        execution.setLogs(execution.getLogs() + "Pipeline completed successfully.\n");
        execution.setEndTime(LocalDateTime.now());
        repository.save(execution);
    }

    private void simulateStage(PipelineExecution execution, String status, String logMessage) {
        execution.setStatus(status);
        repository.save(execution);
        
        try {
            Thread.sleep(3000); // Simulate processing time
        } catch (InterruptedException e) {
            execution.setStatus("FAILED");
            execution.setLogs(execution.getLogs() + "Pipeline interrupted.\n");
            repository.save(execution);
            Thread.currentThread().interrupt();
        }
        
        execution.setLogs(execution.getLogs() + logMessage);
        repository.save(execution);
    }
}