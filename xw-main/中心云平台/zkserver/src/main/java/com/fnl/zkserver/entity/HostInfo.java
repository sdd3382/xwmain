package com.fnl.zkserver.entity;

public class HostInfo {
    private String hostIp;
    private String port;
    private String pid;
    private String serviceName;


    public HostInfo(String hostIp, String port, String pid, String serviceName){
        this.hostIp = hostIp;
        this.port = port;
        this.pid = pid;
        this.serviceName = serviceName;
    }

    public HostInfo(Object ip, Object port, Object pid, Object name) {
    }

    public void setHostIp(String hostIp) {
        this.hostIp = hostIp;
    }

    public void setPort(String port) {
        this.port = port;
    }

    public void setPid(String pid) {
        this.pid = pid;
    }

    public void setServiceName(String serviceName) {
        this.serviceName = serviceName;
    }

    public String getHostIp(){return hostIp;}
    public String getPort(){return port;}
    public String getPid(){return pid;}
    public String getServiceName(){return serviceName;}
}
