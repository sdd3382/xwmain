package com.fnl.zkserver.NodeInfo;


public class metrics_formula {
    //等待时延
    public static double wait_delay(double f_n, double s_ac){
        double wait_delay = s_ac / f_n;
        return wait_delay;
    }
    //本地时延
    public static double local_delay(double f_c, double f_n){
        double comp_delay = f_c / f_n;
        double local_delay = comp_delay;
        return local_delay;
    }
    //总时延
    public static double off_delay(double trans_delay, double f_c, double f_n){
        double comp_delay = f_c / f_n;
        double off_delay = comp_delay + trans_delay;
        return off_delay;
    }
    //本地能耗
    public static double local_energy(double f_c, double f_n, double k){
        double local_energy = k * Math.pow(f_n, 3) * f_c / f_n;
        return local_energy;
    }
    //总能耗
    public static double off_energy(double trans_speed, double f_c, double f_n, double p, double k){
        double trans_energy = trans_speed * p;
        double comp_energy = k * Math.pow(f_n, 3) * f_c / f_n;
        double off_energy = trans_energy + comp_energy;
        return  off_energy;
    }
    //求方差
    public static double vload(double[] load){
        double sum = 0;
        double rval = 0;
        for(int i = 0; i < load.length; i++){
            sum = sum + load[i];
        }
        double means = sum / load.length;
        for(int i = 0; i < load.length; i++){
            rval += Math.pow((load[i] - means), 2);
        }
        double vload = rval / load.length;
        return  vload;
    }
    //成本
    public static double price(double f_c, double f_n, double f_s, double p_c, double p_n, double p_s){
        return p_c * f_c + p_n * f_n + p_s * f_s;
    }
    //更新队列
    public static double update_w(double s_ac, double s_c){
        return s_ac / s_c;
    }
}
