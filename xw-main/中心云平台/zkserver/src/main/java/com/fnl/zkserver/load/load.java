package com.fnl.zkserver.load;

import java.util.*;

import com.fnl.zkserver.Mapper.IP;
import com.fnl.zkserver.Util.GetClass;
import com.fnl.zkserver.Util.get;
import com.fnl.zkserver.Util.getIndex;

public class load {
    static double k = 15; //CPU功率系数
    static double p_sat = 5; //星间传输功率
    public static double[] loadweight = new double[4];
    public static int a , b, c, d;
    static int load_k = 60; //负载系数
    public static int max = 0;
    public static int min = 0;
    public static int[] id;
    public static int node_num;

    private static String clusterNodeIp() {
        String env = System.getenv("CLUSTER_NODE_IP");
        if (env != null && !env.trim().isEmpty()) {
            return env.trim();
        }
        return "10.112.130.111";
    }

    public static void boolload(){
        for(int i = 0; i < node_num; i++){
            if(WriteCPU.getCPU(i) > 0.01){
                System.out.println("CPU负载过高");
            }
            break;
        }
    }
    public static void get_node_num(String nodeip){
        GetClass.getclass();
        GetClass.getCluster();
        Map<String, String> myCluster = new HashMap<String, String>();
        myCluster = GetClass.myCluster;
        int clusterid = Integer.parseInt(String.valueOf(myCluster.get(nodeip)));
        Map<Object, List<String>> send = new HashMap<Object, List<String>>();
        send = get.classification();
        String[] host2 = send.get(clusterid).toArray(new String[send.get(clusterid).size()]);
        id = new int[host2.length];
        for(int i = 0; i < host2.length; i++){
            id[i] = Integer.parseInt(String.valueOf(IP.ID().get(host2[i])));
        }
        max = Arrays.stream(id).max().getAsInt();
        min = Arrays.stream(id).min().getAsInt();
        for(String key : myCluster.keySet()){
            if(Integer.parseInt(String.valueOf(myCluster.get(key))) == clusterid)
                node_num++;
        }
    }

    public static int AOS(int m_candidates, int p_dimensions, int min_value, int max_value, int max_iterations, double PR, int node_num, double[][] transspeed, int[] id){
        //随机生成初始候选解集
        int[][] Xs = initialization(m_candidates, p_dimensions, id);
        // 计算候选解能量
        List<Object> EE = calculate_Es_BS_BE_LE(Xs[0], m_candidates, p_dimensions, transspeed);
        double global_LE = (double) EE.get(3);
        double LE = (double) EE.get(3);
        double[] ES = (double[]) EE.get(0);
        double[] BS = (double[]) EE.get(1);
        int global_X = Xs[0][getIndex.getIndex(ES, global_LE)];
        List all_LE = new ArrayList();
        all_LE.add(LE);
        //开始迭代
        int count = 0;
        while (count < max_iterations){
            //随机生成虚拟层的层数n
            Random random = new Random();
            int n = random.nextInt(8) + 2;
            //将候选解分层
            Map<Integer, List<Integer>> layers = create_layers(ES, m_candidates, n, node_num);
            for(int i = 0; i < n; i++){
                int p = layers.get(i).size();
                if(p <= 0)
                    continue;
                double[] BSk = new double[p_dimensions];
                double BEk = 0;
                double LEk = 0xfffffff;
                for(int j = 0; j < p; j++){
                    for(int m = 0; m < p_dimensions; m++){
                        BSk[m] = BSk[m] + Xs[layers.get(i).get(j)][m];
                    }
                    BEk += ES[layers.get(i).get(j)];
                    if(ES[layers.get(i).get(j)] < LEk){
                        LEk = ES[layers.get(i).get(j)];
                    }
                }
                for(int m = 0; m < p_dimensions; m++){
                    BSk[m] = BSk[m] / p;
                }
                BEk /= p;
                for(int j = 0; j < p; j++){
                    double phi = Math.random();
                    double alpha = Math.random();
                    double beta = Math.random();
                    double gamma = Math.random();
                    double[] tmp = new double[p_dimensions];
                    if(phi > PR){
                        if(ES[layers.get(i).get(j)] >= BEk){
                            double[] LLE = new double[p_dimensions];
                            for(int k = 0; k < p_dimensions; k++){
                                LLE[k] = LE;
                            }
                            for(int k = 0; k < p_dimensions; k++){
                                tmp[k] = Xs[layers.get(i).get(j)][k] + (alpha * (beta * LLE[k] - gamma * BS[k])) / (i + 1);
                            }
                        }else{
                            for(int k = 0; k < p_dimensions; k++){
                                tmp[k] = Xs[layers.get(i).get(j)][k] + alpha * (beta * LEk - gamma * BSk[k]);
                            }
                        }
                    }else{
                        double[] random_vector = new double[p_dimensions];
                        for (int k = 0; k < p_dimensions; k++) {
                            random_vector[k] = Math.random();
                        }
                        for(int k = 0; k < p_dimensions; k++){
                            tmp[k] = Xs[layers.get(i).get(j)][k] + random_vector[k];
                        }
                    }
                    if(in_range(tmp, min_value, max_value)){
                        for(int k = 0; k < p_dimensions; k++){
                            Xs[layers.get(i).get(j)][k] = (int) tmp[k];
                        }
                    }
                }
            }
            EE = calculate_Es_BS_BE_LE(Xs[0], m_candidates, p_dimensions, transspeed);
            count += 1;
            all_LE.add(EE.get(3));
            if((double)EE.get(3) < global_LE){
                global_LE = (double) EE.get(3);
                global_X = Xs[0][getIndex.getIndex(ES, global_LE)];
            }
        }
        return global_X;
    }


    //生成卫星节点与节点之间的通信速率
    public static double[][] transspeed(int node_num){
        double[][] trans_speed = new double[node_num][node_num];
        for(int i = 0; i < node_num; i++){
            for(int j = 0; j < node_num; j++){
                trans_speed[i][j] = (Math.random() + 3) * 0.001; //通信速率[0.003-0.004]Gbit/s
            }
        }
        return trans_speed;
    }


    public static int[][] initialization(int m_candidates, int p_dimensions, int[] id){
        int[][] candidates = new int[m_candidates][p_dimensions];
        for(int i = 0; i < m_candidates; i++) {
            for(int j = 0; j < p_dimensions; j++){
                Random random = new Random();
                int index = random.nextInt(id.length);
                candidates[i][j] = id[index];
            }
        }
        return candidates;
    }
    public static double E(int X, double[][] trans_speed){
        double delay = generate.task.f_c / generate.whole_node.get(getIndex.GetIndex(id, X)).f_n + generate.task.b / trans_speed[generate.task.n_i][getIndex.GetIndex(id, X)];
        double energy = k * Math.pow(generate.task.f_n, 3) * generate.task.f_c / generate.whole_node.get(getIndex.GetIndex(id, X)).f_n + trans_speed[generate.task.n_i][getIndex.GetIndex(id, X)] * p_sat;
        double price = generate.whole_node.get(getIndex.GetIndex(id, X)).p_c * generate.task.f_c + generate.whole_node.get(getIndex.GetIndex(id, X)).p_n * generate.task.f_n + generate.whole_node.get(getIndex.GetIndex(id, X)).p_s * generate.task.f_s;
        double load = load_k * (generate.task.f_c / generate.whole_node.get(getIndex.GetIndex(id, X)).s_c + WriteCPU.getCPU(getIndex.GetIndex(id, X)) / 100);
        double result = delay * loadweight[0] + energy * loadweight[1] + price * loadweight[2] * load * loadweight[3];
        return result;
    }

    public static List<Object> calculate_Es_BS_BE_LE(int[] Xs, int m_candidates, int p_dimensions, double[][] trans_speed){
        double[] ES = new double[p_dimensions];
        double[] BE = new double[p_dimensions];
        //计算候选解能量
        for(int i = 0; i < Xs.length; i++){
            ES[i] = E(Xs[i], trans_speed);
            BE[i] = ES[i];
        }
        //计算最低能量
        double LE = Arrays.stream(ES).min().getAsDouble();
        //计算结合态
        double[] BS = new double[p_dimensions];
        for(int i = 0; i < p_dimensions; i++){
            BS[i] = Xs[i];
            BS[i] = BS[i] / m_candidates;
        }
        List<Object> EE = new ArrayList<>();
        EE.add(ES);
        EE.add(BS);
        EE.add(BE);
        EE.add(LE);
        return EE;
    }

    public static double gauss(double u, double sigma, double min_value, double max_value){
        double random_value;
        Random r = new Random();
        random_value = sigma * r.nextGaussian() + u;
        while(random_value < min_value || random_value > max_value){
            random_value = sigma * r.nextGaussian() + u;
        }
        return random_value;
    }

    public static Map<Integer, List<Integer>> create_layers(double[] ES, int m_candidates, int n, int node_num){
        double[] ES_sort = new double[node_num];
        for(int i = 0; i < node_num; i++){
            ES_sort[i] = ES[i];
        }
        Arrays.sort(ES_sort);
        for(int i = 0; i < ES_sort.length / 2; i++){
            double temp = ES_sort[i];
            ES_sort[i] = ES_sort[ES_sort.length-1-i];
            ES_sort[ES_sort.length-1-i] = temp;
        }
        int[] count = new int[n];
        for(int i = 0; i < m_candidates; i++){
            double random_value = gauss(1.5, (n-1.5) / 3, 0, n);
            count[(int) Math.floor(random_value)] += 1;
        }
        Map<Integer, List<Integer>> layers = new HashMap<>();
        int index = 0;
        for(int i = 0; i < n; i++){
            layers.put(i, new ArrayList<>());
            for(int j = 0; j < count[i]; j++){
                layers.get(i).add(getIndex.getIndex(ES, ES_sort[index]));
                index += 1;
            }
        }
        return layers;
    }
    public static boolean in_range(double[] X, int min_value, int max_value){
        boolean flag = true;
        for(int i = 0; i < X.length; i++){
            if(X[i] < min_value || X[i] >= max_value){
                flag = false;
                break;
            }
        }
        return flag;
    }

    public static void main(String[] args) {
        boolload();
        get_node_num(clusterNodeIp());
        double[][] transspeed = transspeed(node_num);
        generate.set(node_num);
        transspeed(node_num);
        loadweight[0] = 0.25;
        loadweight[1] = 0.25;
        loadweight[2] = 0.25;
        loadweight[3] = 0.25;
        int all_target = AOS(node_num, node_num, min ,max, 5, 0.1, node_num, transspeed, id);
        System.out.println(all_target);
    }
}
