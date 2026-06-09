package com.fnl.zkserver.load;

public class node {
    double f_n; //计算能力(0.05,0.5)GCPU/S
    double s_c; //计算资源(20,40)GCPU
    double s_n; //网络资源(50,100)band
    double s_s; //存储资源(10,20)M
    double w; //CPU占用率
    double p_c; //计算定价(0.5,0.8)百元/GCPU
    double p_n; //网络定价(0.4,0.5)百元/band
    double p_s; //存储定价(0.4,0.5)百元/M
    int idx; //节点标号

    public double getF_n() {
        return f_n;
    }

    public void setF_n(double f_n) {
        this.f_n = f_n;
    }

    public double getS_c() {
        return s_c;
    }

    public void setS_c(double s_c) {
        this.s_c = s_c;
    }

    public double getS_n() {
        return s_n;
    }

    public void setS_n(double s_n) {
        this.s_n = s_n;
    }

    public double getS_s() {
        return s_s;
    }

    public void setS_s(double s_s) {
        this.s_s = s_s;
    }

    public double getW() {
        return w;
    }

    public void setW(double w) {
        this.w = w;
    }

    public double getP_c() {
        return p_c;
    }

    public void setP_c(double p_c) {
        this.p_c = p_c;
    }

    public double getP_n() {
        return p_n;
    }

    public void setP_n(double p_n) {
        this.p_n = p_n;
    }

    public double getP_s() {
        return p_s;
    }

    public void setP_s(double p_s) {
        this.p_s = p_s;
    }

    public int getIdx() {
        return idx;
    }

    public void setIdx(int idx) {
        this.idx = idx;
    }


}
