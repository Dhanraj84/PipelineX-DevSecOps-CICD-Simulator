import os

base_dir = "C:/Users/ASUS/OneDrive/Desktop/PipelineX – DevSecOps CICD Simulator/backend/src/main/java/com/example/demo"

files = {
    "dto/AuthRequest.java": """package com.example.demo.dto;

import lombok.Data;

@Data
public class AuthRequest {
    private String username;
    private String password;
    private String role; // Optional for login, required for signup
}""",

    "dto/AuthResponse.java": """package com.example.demo.dto;

import lombok.AllArgsConstructor;
import lombok.Data;

@Data
@AllArgsConstructor
public class AuthResponse {
    private String token;
    private String username;
    private String role;
}""",

    "controller/AuthController.java": """package com.example.demo.controller;

import com.example.demo.dto.AuthRequest;
import com.example.demo.dto.AuthResponse;
import com.example.demo.model.User;
import com.example.demo.repository.UserRepository;
import com.example.demo.security.JwtUtil;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.util.Optional;

@RestController
@RequestMapping("/api/auth")
public class AuthController {
    
    private final UserRepository userRepository;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;

    public AuthController(UserRepository userRepository, PasswordEncoder passwordEncoder, JwtUtil jwtUtil) {
        this.userRepository = userRepository;
        this.passwordEncoder = passwordEncoder;
        this.jwtUtil = jwtUtil;
    }

    @PostMapping("/signup")
    public ResponseEntity<?> signup(@RequestBody AuthRequest request) {
        if (userRepository.findByUsername(request.getUsername()).isPresent()) {
            return ResponseEntity.badRequest().body("Username already exists");
        }
        User user = User.builder()
                .username(request.getUsername())
                .password(passwordEncoder.encode(request.getPassword()))
                .role(request.getRole() != null ? request.getRole() : "DEVELOPER")
                .build();
        userRepository.save(user);
        return ResponseEntity.ok("User registered successfully");
    }

    @PostMapping("/login")
    public ResponseEntity<?> login(@RequestBody AuthRequest request) {
        Optional<User> userOpt = userRepository.findByUsername(request.getUsername());
        if (userOpt.isPresent() && passwordEncoder.matches(request.getPassword(), userOpt.get().getPassword())) {
            User user = userOpt.get();
            String token = jwtUtil.generateToken(user.getUsername(), user.getRole());
            return ResponseEntity.ok(new AuthResponse(token, user.getUsername(), user.getRole()));
        }
        return ResponseEntity.status(401).body("Invalid credentials");
    }
}""",

    "controller/ProjectController.java": """package com.example.demo.controller;

import com.example.demo.model.Project;
import com.example.demo.model.User;
import com.example.demo.repository.ProjectRepository;
import com.example.demo.repository.UserRepository;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/projects")
public class ProjectController {
    private final ProjectRepository projectRepository;
    private final UserRepository userRepository;

    public ProjectController(ProjectRepository projectRepository, UserRepository userRepository) {
        this.projectRepository = projectRepository;
        this.userRepository = userRepository;
    }

    @GetMapping
    public List<Project> getAllProjects() {
        return projectRepository.findAll();
    }

    @PostMapping
    public ResponseEntity<?> createProject(@RequestBody Project project) {
        String username = SecurityContextHolder.getContext().getAuthentication().getName();
        Optional<User> userOpt = userRepository.findByUsername(username);
        if (!userOpt.isPresent()) return ResponseEntity.status(401).build();

        project.setOwner(userOpt.get());
        projectRepository.save(project);
        return ResponseEntity.ok(project);
    }
}""",
    
    "service/PipelineService.java": """package com.example.demo.service;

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
        simulateStage(execution, "BUILDING", "Starting build phase...\\nCompiling code...\\nBuild successful.\\n");
        if (execution.getStatus().equals("FAILED")) return;

        simulateStage(execution, "TESTING", "Starting test phase...\\nRunning unit tests...\\nTests passed.\\n");
        if (execution.getStatus().equals("FAILED")) return;

        simulateStage(execution, "DEPLOYING", "Starting deployment phase...\\nDeploying to staging environment...\\nDeployment successful.\\n");
        if (execution.getStatus().equals("FAILED")) return;

        execution.setStatus("SUCCESS");
        execution.setLogs(execution.getLogs() + "Pipeline completed successfully.\\n");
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
            execution.setLogs(execution.getLogs() + "Pipeline interrupted.\\n");
            repository.save(execution);
            Thread.currentThread().interrupt();
        }
        
        execution.setLogs(execution.getLogs() + logMessage);
        repository.save(execution);
    }
}""",

    "config/AsyncConfig.java": """package com.example.demo.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableAsync;

@Configuration
@EnableAsync
public class AsyncConfig {
}""",

    "controller/PipelineController.java": """package com.example.demo.controller;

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
                .logs("Pipeline triggered by user.\\n")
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
}"""
}

for rel_path, content in files.items():
    full_path = os.path.join(base_dir, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)

print("Controllers and Services created successfully.")
