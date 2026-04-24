package com.example.demo.repository;

import com.example.demo.model.PipelineExecution;
import org.springframework.data.jpa.repository.JpaRepository;
import java.util.List;

public interface PipelineExecutionRepository extends JpaRepository<PipelineExecution, Long> {
    List<PipelineExecution> findByProjectIdOrderByStartTimeDesc(Long projectId);
}