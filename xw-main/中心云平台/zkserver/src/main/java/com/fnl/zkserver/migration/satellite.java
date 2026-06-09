package com.fnl.zkserver.migration;

public class satellite {
    int idx_s;//当前卫星序号

    int A_max_s;//当前卫星最大接入次数
    int A_re_s;//当前卫星剩余接入次数

    double T_re_s;//卫星的最大剩余服务时间
    double T_e_s;//卫星向用户提供服务的截止时间
    double T_h_S;//切换发生的时间

    double C_re_s;//卫星剩余的多维度资源容量
    double C_max_s;//卫星自身最大资源容量

    double Cpu_s;//当前卫星所能提供的CPU计算能力


    public satellite() {
    }

    public satellite(int idx_s, int a_max_s, int a_re_s, double t_re_s, double t_e_s, double t_h_S, double c_re_s, double c_max_s, double cpu_s) {
        this.idx_s = idx_s;
        A_max_s = a_max_s;
        A_re_s = a_re_s;
        T_re_s = t_re_s;
        T_e_s = t_e_s;
        T_h_S = t_h_S;
        C_re_s = c_re_s;
        C_max_s = c_max_s;
        Cpu_s = cpu_s;
    }

    public int getIdx_s() {
        return idx_s;
    }

    public void setIdx_s(int idx_s) {
        this.idx_s = idx_s;
    }

    public int getA_max_s() {
        return A_max_s;
    }

    public void setA_max_s(int a_max_s) {
        A_max_s = a_max_s;
    }

    public int getA_re_s() {
        return A_re_s;
    }

    public void setA_re_s(int a_re_s) {
        A_re_s = a_re_s;
    }

    public double getT_re_s() {
        return T_re_s;
    }

    public void setT_re_s(double t_re_s) {
        T_re_s = t_re_s;
    }

    public double getT_e_s() {
        return T_e_s;
    }

    public void setT_e_s(double t_e_s) {
        T_e_s = t_e_s;
    }

    public double getT_h_S() {
        return T_h_S;
    }

    public void setT_h_S(double t_h_S) {
        T_h_S = t_h_S;
    }

    public double getC_re_s() {
        return C_re_s;
    }

    public void setC_re_s(double c_re_s) {
        C_re_s = c_re_s;
    }

    public double getC_max_s() {
        return C_max_s;
    }

    public double getCpu_s() {
        return Cpu_s;
    }

    public void setCpu_s(double cpu_s) {
        Cpu_s = cpu_s;
    }

    public void setC_max_s(double c_max_s) {
        C_max_s = c_max_s;
    }

    //income函数中计算迁移收益的权重
    static double a1 = 0.7;
    static double a2 = 0.1;
    static double a3 = 0.2;

    //迁移收益函数
    public double income() {

        double Mincome = a1 * T_re_s + a2 * A_re_s + C_re_s;

        return Mincome;
    }

    //打印卫星信息
    public void print_Sats() {
        System.out.println(" 卫星:" + this.getIdx_s()
                + " 最大接入次数：" + this.getA_max_s()
                + " 最大资源容量：" + this.getC_max_s()
                + " 剩余接入次数：" + this.getA_re_s()
                + " 剩余资源容量：" + this.getC_re_s()
                + " 服务截止时间：" + this.getT_e_s()
                + " 切换发生时间：" + this.getT_h_S()
                + " 能够提供的cpu计算能力：" + this.getCpu_s()
                + " 最大剩余服务时间：" + this.getT_re_s());
    }

    //迁移成本函数
    // 参数(待迁移卫星，正在被执行迁移决策的用户)
    public double Mcost(user u) {

        //迁移总成本

        double mcost = 0;

        double Bw = 6;//先将链路间带宽设为常量，后续再看情况改

        //设置计算权重
        double w1 = 0.9;
        double w2 = 0.01;
        double w3 = 0.019;

        double Pexe = 1;//硬件功率（执行功率）
        double Pcom = 0.6;//通信功率


        //定义时延成本
        double Dcost = 0;
        double Dtr = 0;
        double Dexe = 0;

        //定义能耗成本
        double Ecost = 0;
        double Eexe = 0;
        double Ecom = 0;

        //定义带宽成本
        double Bwcost = 0;


        if (u.getLoc_u() == idx_s) {
            //此时用户就在该卫星上请求服务
            Dtr = 0;
            //此时不迁移，但仍将服务执行时间列为迁移成本
            Dexe = u.getPKt() / Cpu_s;
            Dcost = Dexe + Dtr;

            //此时不迁移没有传输能耗，仅有执行能耗
            Ecom = 0;
            Eexe = Pexe * Dexe;
            Ecost = Ecom + Eexe;

            //不迁移无带宽成本
            Bwcost = 0;


        } else if (u.getLoc_u() != idx_s) {
            //此时用户服务不在所选卫星上，即卫星idxK是候选迁移卫星之一，进一步计算迁移成本
            //时延成本
            Dtr = u.getPKt() / Bw;
            Dexe = u.getPKt() / Cpu_s;
            Dcost = Dexe + Dtr;

            //能耗成本
            Eexe = Pexe * Dexe;
            Ecom = Pcom * Dtr;
            Ecost = Ecom + Eexe;

            //带宽成本
            Bwcost = 3 * Bw;//此处带宽成本设为常量（3条链路，每条链路带宽一样）

        }
        mcost = w1 * Dcost + w2 * Bwcost + w3 * Ecost;
        return mcost;
    }
}
