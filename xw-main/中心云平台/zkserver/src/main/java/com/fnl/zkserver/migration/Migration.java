package com.fnl.zkserver.migration;

import java.util.ArrayList;
import java.util.Random;

public class Migration {
    //迁移仿真参数设置
    //权重
    public static double w1 = 0.7;
    public static double w2 = 0.25;
    public static double w3 = 0.05;

    //卫星总数
    public static int numOfSat = 10;

    //用户数量
    public static int numOfUser = 100;//100个用户

    public static ArrayList<satellite> initOfsatellite(int numOfSat, ArrayList<user> users) {
        ArrayList<satellite> satellites = new ArrayList<>();
        Random r=new Random();
        for (int i = 0; i < numOfSat; i++) {
            int sumi_A_u = 0;//定义中间变量存储第i颗卫星当前被占用的接入次数
            double sumi_C_u = 0;//定义中间变量记录第i颗卫星目前被用户占用的资源情况
            satellite s = new satellite();
            s.setIdx_s(i);//记录卫星序号
            s.setA_max_s(r.nextInt(50)+100);//初步设置每个卫星的最大接入次数为100次
            s.setCpu_s(r.nextDouble() * 0.5);//当前卫星所能提供的cpu计算能力
            s.setT_re_s(r.nextInt(1000));
            int seed=r.nextInt(9);
            if(seed<=3){
                s.setT_re_s(0);
            }else {
                s.setT_re_s(r.nextInt(1000));
            }

            for (int j = 0; j < users.size(); j++) {
                if (users.get(j).getLoc_u() == i) {
                    sumi_A_u = sumi_A_u + users.get(j).getA_u();
                    sumi_C_u = sumi_C_u + users.get(j).getC_u();
                }

            }
            s.setA_re_s(s.getA_max_s() - sumi_A_u);//第i颗卫星当前的最大剩余接入次数
            s.setC_max_s(r.nextInt(10)+20);//卫星的最大多为资源容量
            s.setC_re_s(s.getC_max_s() - sumi_C_u);//卫星的剩余资源容量



            satellites.add(s);
        }
        return satellites;

    }

    public static ArrayList<user> initOfuser(int numOfUser) {

        ArrayList<user> users = new ArrayList<>();
        Random r = new Random();
        for (int i = 0; i < numOfUser; i++) {
            int location = r.nextInt(10);
            user u = new user();
            u.setLoc_u(location);//当前用户所在卫星
            u.setA_u(r.nextInt(10));//当前用户所要占用的接入次数
            u.setC_u(r.nextDouble() * 300 / 1024);//当前用户所占用的资源（所需要占用的资源）GB为单位(0-300MB内)
            u.setId_u(i);//用户id
            u.setT_u(r.nextDouble() * 10);//当前用户需要占用的服务时间s为单位(此处假设0-10s)
            u.setPKt(r.nextDouble() * 300 / 1024);//当前用户所要（传输）计算的数据量
            users.add(u);
        }
//        users.get(6).setLoc_u(3);
        return users;
    }


    public static int[] MGR() {


        ArrayList<user> arr_Use = new ArrayList<>();//存储用户队列
        ArrayList<satellite> arr_Sat = new ArrayList<>();//存储卫星队列
        arr_Use = initOfuser(100);

        arr_Sat = initOfsatellite(10, arr_Use);


        //选择用户6，遍历卫星做迁移决策

        int best_idx=0;//记录最佳卫星的编号
        double Moptim=0;
        for (int i = 0; i < arr_Sat.size(); i++) {
            double temp;
            temp=arr_Sat.get(i).income()/10-arr_Sat.get(i).Mcost(arr_Use.get(6));//前一个数除以100为了减小权重

            if (temp>Moptim){
                Moptim=temp;
                best_idx=i;
            }
        }

        AOS_M.AOSS(1, 1, 0, 10, 100, 0.1, 10, arr_Use, arr_Sat, 6);

        double[] globalX = new double[AOS_M.global_X.size()];

        for (int i = 0; i < AOS_M.global_X.size(); i++) {
            globalX[i] = AOS_M.global_X.get(i);

        }


        int[] mapping = Mapping.mapping(globalX, AOS_M.global_X.size());


        for (int i = 0; i < AOS_M.global_X.size(); i++) {
            System.out.println(mapping[i]);
        }
        System.out.println(arr_Use.get(6).getLoc_u());
        System.out.println(best_idx);
        System.out.println(Moptim);
        System.out.println("用户6位于卫星："+arr_Use.get(6).getLoc_u()+"上"+"==="
                +"即将迁移到第:"+best_idx+"颗卫星上"+"==="
                +"迁移目标函数值为："+Moptim
        );

        final int INF = Integer.MAX_VALUE;
        int nodeNum = 10;
        int[][] Map = {

                {0, 12, INF, INF, INF, 16, 14, INF, 9, 10},
                {12, 0, 10, INF, INF, 7, INF, 8, 6, INF},
                {INF, 10, 0, 3, INF, 6, INF, INF, 5, 6},
                {INF, INF, 3, 0, 4, 6, INF, 10, 1, INF},
                {INF, INF, 5, 4, 0, INF, 8, 3, INF, 7},
                {16, INF, 6, INF, 2, 0, INF, INF, 8, 4},
                {6, 4, 11, INF, 8, INF, 0, 5, INF, 7},
                {1, INF, 4, INF, 10, 9, INF, 0, 6, 13},
                {8, INF, 5, INF, 7, 9, INF, 5, 0, 6},
                {INF, 11, INF, 6, 8, INF, 5, INF, 6, 0}

        };

        int[] roadLine = Dijkstra.dijkstra(nodeNum, Map, arr_Use.get(6).getLoc_u(), mapping[AOS_M.global_X.size()-1]);
        int[] destSatAndRoad=new int[roadLine.length+1];
        for (int i = 0; i < roadLine.length + 1; i++) {
            if(i==0){
                destSatAndRoad[i]=mapping[AOS_M.global_X.size()-1];
            }else{
                destSatAndRoad[i]=roadLine[i-1];
            }
        }
        for (int i = 0; i < arr_Use.size(); i++) {
            arr_Use.get(i).print_Uses();
        }
        for (int i = 0; i < arr_Sat.size(); i++) {
            arr_Sat.get(i).print_Sats();
        }
        return destSatAndRoad;
    }
}
