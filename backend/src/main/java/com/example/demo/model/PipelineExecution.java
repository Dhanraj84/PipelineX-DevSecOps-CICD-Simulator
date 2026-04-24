package com.example.demo.model;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "pipeline_executions")
@Data @NoArgsConstructor @AllArgsConstructor @Builder
public class PipelineExecution {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "project_id", nullable = false)
    private Project project;
    
    @Column(nullable = false)
    private String status; // PENDING, BUILDING, TESTING, DEPLOYING, SUCCESS, FAILED
    
    @Column(columnDefinition = "TEXT")
    private String logs;
    
    private LocalDateTime startTime;
    private LocalDateTime endTime;
}