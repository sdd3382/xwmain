package com.fnl.zkserver.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;

@TableName("deploy")
public class Deploy {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Double timestamp;
    private String sourceNode;
    private String nodeName;
    private String nodeIp;
    private String transmissionPath;
    private String strategy;
    private String relativeOptimizationParam;

    public Deploy() {
    }

    public Long getId() {
        return id;
    }

    public void setId(Long id) {
        this.id = id;
    }

    public Double getTimestamp() {
        return timestamp;
    }

    public void setTimestamp(Double timestamp) {
        this.timestamp = timestamp;
    }

    public String getSourceNode() {
        return sourceNode;
    }

    public void setSourceNode(String sourceNode) {
        this.sourceNode = sourceNode;
    }

    public String getNodeName() {
        return nodeName;
    }

    public void setNodeName(String nodeName) {
        this.nodeName = nodeName;
    }

    public String getNodeIp() {
        return nodeIp;
    }

    public void setNodeIp(String nodeIp) {
        this.nodeIp = nodeIp;
    }

    public String getTransmissionPath() {
        return transmissionPath;
    }

    public void setTransmissionPath(String transmissionPath) {
        this.transmissionPath = transmissionPath;
    }

    public String getStrategy() {
        return strategy;
    }

    public void setStrategy(String strategy) {
        this.strategy = strategy;
    }

    public String getRelativeOptimizationParam() {
        return relativeOptimizationParam;
    }

    public void setRelativeOptimizationParam(String relativeOptimizationParam) {
        this.relativeOptimizationParam = relativeOptimizationParam;
    }
}
