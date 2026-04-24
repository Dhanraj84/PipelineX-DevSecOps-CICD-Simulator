package com.example.demo.controller;

import com.example.demo.model.PipelineExecution;
import com.example.demo.model.Project;
import com.example.demo.repository.PipelineExecutionRepository;
import com.example.demo.repository.ProjectRepository;
import com.example.demo.service.PipelineService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/pipelines")
public class PipelineController {
    
    private final PipelineExecutionRepository pipelineRepository;
    private final ProjectRepository projectRepository;
    private final PipelineService pipelineService;

    public PipelineController(PipelineExecutionRepository pipelineRepository, ProjectRepository projectRepository, PipelineService pipelineService) {
        this.pipelineRepository = pipelineRepository;
        this.projectRepository = projectRepository;
        this.pipelineService = pipelineService;
    }

    @PostMapping("/trigger/{projectId}")
    public ResponseEntity<?> triggerPipeline(@PathVariable Long projectId) {
        Optional<Project> projectOpt = projectRepository.findById(projectId);
        if (!projectOpt.isPresent()) return ResponseEntity.badRequest().body("Project not found");

        PipelineExecution execution = PipelineExecution.builder()
                .project(projectOpt.get())
                .status("PENDING")
                .logs("Pipeline triggered by user.\n")
                .startTime(LocalDateTime.now())
                .build();
        
        pipelineRepository.save(execution);
        pipelineService.startSimulation(execution);
        
        return ResponseEntity.ok(execution);
    }

    @GetMapping("/{projectId}")
    public ResponseEntity<?> getExecutions(@PathVariable Long projectId) {
        List<PipelineExecution> executions = pipelineRepository.findByProjectIdOrderByStartTimeDesc(projectId);
        return ResponseEntity.ok(executions);
    }
}