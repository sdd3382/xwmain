package com.fnl.zkserver.load;

public class task {
    public static double b; //任务数据量(0.0001,0.0005)Gbits,获取图片大小并转换单位为Gbits
    double f_c ; //任务计算资源需求(0.04,0.2)GCPU
    double f_n; //网络资源需求(0.1,0.5)band
    double f_s; //存储资源需求(0.5,1)M
    int n_i; //任务生成节点(0,10)

    public double getB() {
        return b;
    }

    public void setB(double b) {
        this.b = b;
    }

    public double getF_c() {
        return f_c;
    }

    public void setF_c(double f_c) {
        this.f_c = f_c;
    }

    public double getF_n() {
        return f_n;
    }

    public void setF_n(double f_n) {
        this.f_n = f_n;
    }

    public double getF_s() {
        return f_s;
    }

    public void setF_s(double f_s) {
        this.f_s = f_s;
    }

    public int getN_i() {
        return n_i;
    }

    public void setN_i(int n_i) {
        this.n_i = n_i;
    }
}
