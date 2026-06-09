package com.fnl.zkserver.migration;

public class user {
    int id_u;//用户id
    double T_u;//用户占用的服务时间
    int A_u;//用户需要占用的接入次数
    double C_u;//用户占用的多维资源容量

    int Loc_u;//当前用请求服务的卫星序号
    double PKt;//所需传输的数据量

    public user() {
    }

    public user(int id_u, double t_u, int a_u, double c_u, int loc_u, double PKt) {
        this.id_u = id_u;
        T_u = t_u;
        A_u = a_u;
        C_u = c_u;
        Loc_u = loc_u;
        this.PKt = PKt;
    }

    public int getId_u() {
        return id_u;
    }

    public void setId_u(int id_u) {
        this.id_u = id_u;
    }

    public double getT_u() {
        return T_u;
    }

    public void setT_u(double t_u) {
        T_u = t_u;
    }

    public int getA_u() {
        return A_u;
    }

    public void setA_u(int a_u) {
        A_u = a_u;
    }

    public double getC_u() {
        return C_u;
    }

    public void setC_u(double c_u) {
        C_u = c_u;
    }

    public int getLoc_u() {
        return Loc_u;
    }

    public void setLoc_u(int loc_u) {
        Loc_u = loc_u;
    }

    public double getPKt() {
        return PKt;
    }

    public void setPKt(double PKt) {
        this.PKt = PKt;
    }

    public void print_Uses() {
        System.out.println(" 用户:" + this.getId_u()
                + " 位于卫星" + this.getLoc_u()
                + " 占用的服务时间：" + this.getT_u()
                + " 需要的接入次数" + this.getA_u()
                + " 待（传输）计算的数据量大小" + this.getPKt()+"GB"
                + " 占用多位资源容量" + this.getC_u());

    }
}
