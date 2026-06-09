package com.fnl.zkserver.migration;

import java.util.*;

public class AOS_M {
    static List<Object> EE = new ArrayList<>();
    public static List<Double> global_X = new ArrayList<>();
    static double global_LE;
    static List<Double> All_LE = new ArrayList<>();

    public static void AOSS(int m_candidates, int p_dimensions, int min_value, int max_value, int max_iterations, double PR, int node_num, ArrayList<user> arr_Use,ArrayList<satellite> arr_Sat,int id_U){

        double[][] Xs = initialization(m_candidates, p_dimensions, min_value, max_value);
        EE = calculate_ES_BS_BE_LE(Xs, m_candidates, p_dimensions,arr_Use,arr_Sat,id_U);
        global_LE = (double) EE.get(3);
        double LE = (double) EE.get(3);
        double[] ES = (double[]) EE.get(0);
        double[] BS = (double[]) EE.get(1);
        Arrays.sort(ES);
        for(double x: Xs[Arrays.binarySearch(ES, LE)]){
            global_X.add(x);
        }
        All_LE = new ArrayList<Double>();
        All_LE.add(LE);
        //开始AOS迭代
        int count = 0;
        while(count < max_iterations) {
            //随机生成虚拟层层数n
            Random rand = new Random();
            int n = 2 + rand.nextInt(8);
            //将候选解分层
            Map layers = create_layers(ES, m_candidates, n);
            //遍历每一层
            for (int m = 0; m < n; m++) {
                Integer[] tmpp = (Integer[]) layers.get(m);
                double[] ll = Arrays.stream(tmpp).mapToDouble(Integer::doubleValue).toArray();
                int p = ll.length;
                if (p <= 0) {
                    continue;
                }
                double[] BSk = new double[p_dimensions];
                double BEk = 0;
                double LEk = 0;
                for (int i = 0; i < p; i++) {
                    double[] BSS = Xs[(int) ll[i]];
                    double ESS = ES[(int) ll[i]];
                    for (int j = 0; j < p_dimensions; j++) {
                        BSk[j] = BSk[j] + BSS[j];
                    }
                    BEk += ESS;
                    if (ES[(int) ll[i]] > LEk) {
                        LEk = ES[(int) ll[i]];
                    }
                }
                for (int i = 0; i < p_dimensions; i++) {
                    BSk[i] /= p;
                }
                BEk /= p;
                //光子对电子进行作用
                for (int i = 0; i < p; i++) {
                    double phi = Math.random();
                    double alpha = Math.random();
                    double beta = Math.random();
                    double gamma = Math.random();
                    double[] tmp = new double[p_dimensions];
                    //若phi大于等于PR，则光子进行作用
                    if (phi >= PR) {
                        //若大于该层结合能，则释放光子
                        if (ES[(int) ll[i]] <= LEk) {
                            tmp[i] = Xs[(int) ll[i]][i] + (alpha * (beta * LE * p_dimensions) - gamma * BS[i]) / (m + 1);
                        }
                        //若小于该层结合能，则吸收光子
                        else {
                            tmp[i] = Xs[(int) ll[i]][i] + (alpha * beta * LEk - gamma * BSk[i]);
                        }
                    }
                    // 若phi小于PR，则光子不进行作用
                    else {
                        double[] random_vector = new double[p_dimensions];
                        for (int j = 0; j < p_dimensions; j++) {
                            random_vector[j] = Math.random();
                        }
                        for (int j = 0; j < p_dimensions; j++) {
                            tmp[j] = Xs[(int) ll[i]][j] + random_vector[j];
                        }
                    }
                    if (in_range(tmp, min_value, max_value)) {
                        for (int j = 0; j < p_dimensions; j++) {
                            Xs[(int) ll[i]][j] = tmp[j];
                        }
                    }
                }
            }
            EE = calculate_ES_BS_BE_LE(Xs, m_candidates, p_dimensions,arr_Use,arr_Sat,id_U);
            count += 1;
            All_LE.add(LE);
            //判断是否为全局最优解
            if (LE > global_LE) {
                global_LE = LE;
                for(double x: Xs[Arrays.binarySearch(ES, LE)]){
                    global_X.add(x);
                }
            }
        }
    }
    public static double[][] initialization(int m_candidates, int p_dimensions, int min_value, int max_value) {

        double[][] candidates = new double[m_candidates][p_dimensions];

        for(int i = 0; i < m_candidates; i++) {
            for(int j = 0; j < p_dimensions; j++){
                double random_value = min_value + (max_value - min_value) * Math.random();
                candidates[i][j] = random_value;
            }
        }
        return candidates;
    }

    public static double E(double[] Xi,int p_dimension, ArrayList<user> arr_Use,ArrayList<satellite> arr_Sat,int id_U){
        double result=0;

        int[] id_Sat = Mapping.mapping(Xi, p_dimension);

        double C_mean=0;
        double C_var=0;
        for (int i = 0; i < arr_Sat.size(); i++) {
            C_mean+=arr_Sat.get(i).C_re_s;
        }
        C_mean=C_mean/arr_Sat.size();
        //负载均衡计算
        for (int i = 0; i < arr_Sat.size(); i++) {
            C_var+=Math.pow(arr_Sat.get(i).C_re_s-C_mean,2);
        }
        C_var=C_var/arr_Sat.size();

        result+=arr_Sat.get(id_Sat[0]).income()/10-arr_Sat.get(id_Sat[0]).Mcost(arr_Use.get(id_U))-C_var/100;




        return result;

    }

    public static List<Object> calculate_ES_BS_BE_LE(double[][] Xs, int m_candidates, int p_dimensions,ArrayList<user> arr_Use,ArrayList<satellite> arr_Sat,int id_U){
        double[] ES = new double[m_candidates];
        double[] Xi = new double[p_dimensions];
        double BE = 0, LE = 0;
        for(int i = 0; i < m_candidates; i++){
            for(int j = 0; j < p_dimensions; j++){
                Xi[j] = Xs[i][j];
            }
            ES[i] = E(Xi, p_dimensions,arr_Use,arr_Sat,id_U);
        }
        double[] BS = new double[p_dimensions];
        for(int i = 0; i < m_candidates; i++){
            for(int j =0; j < p_dimensions; j++){
                BS[j] = BS[j] + Xs[i][j];
            }
        }
        for(int i =0; i < p_dimensions; i++){
            BS[i] = BS[i] / m_candidates;
        }
        for(int i = 0; i < m_candidates; i++){
            double a = 0;
            a += ES[i];
            BE = a / m_candidates;
            LE = ES[0];
            if(LE > ES[i]){
                LE = ES[i];
            }
        }
        List<Object> EE = new ArrayList<>();
        EE.add(ES);
        EE.add(BS);
        EE.add(BE);
        EE.add(LE);
        return EE;
    }

    public static double gauss(double u, double sigma, double min_value, double max_value){
        double random_value = 0;
        Random r = new Random();
        random_value = sigma * r.nextGaussian() + u;
        while(random_value < min_value || random_value > max_value){
            random_value = sigma * r.nextGaussian() + u;
        }
        return random_value;
    }

    public static Map create_layers(double[] ES, int m_candidates, int n){
        double[] ES_sort = ES;
        Arrays.sort(ES_sort);
        int[] count = new int[n];
        for(int i = 0; i < m_candidates; i++){
            double random_value = gauss(1.5, (n-1.5) / 3, 0, n);
            count[(int) Math.floor(random_value)] += 1;
        }
        Map<Integer,Integer[]> layers = new HashMap<Integer,Integer[]>();
        int index = 0;
        for(int i = 0; i < n; i++){
            Integer[] BB = new Integer[count[i]];
            for(int j = 0; j < count[i]; j++){
                BB[j] = Arrays.binarySearch(ES, ES_sort[index]);
                index += 1;
            }
            layers.put(i, BB);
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
}
