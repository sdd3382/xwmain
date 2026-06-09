package com.fnl.zkserver.load;

import com.fnl.zkserver.Util.getpicSize;

import java.util.ArrayList;
import java.util.List;
import java.util.Random;

public class generate {
    static List<node> whole_node = new ArrayList<>();
    public static task task = new task();
    //生成节点参数
    public static void generate_node(int node_num){
        for(int i = 0; i < node_num; i++){
            node node = new node();
            node.f_n = Math.random() / 100 * 0.45 + 0.05;
            node.s_c = Math.random() * 20 + 20;
            node.s_n = Math.random() * 50 + 50;
            node.s_s = Math.random() * 10 + 10;
            node.p_n = Math.random() / 10 + 0.4;
            node.p_s = Math.random() / 10 + 0.4;
            node.p_c = Math.random() / 10 * 3 + 0.5;
            node.idx = i;
            whole_node.add(node);
        }
    }
    //生成任务参数
    public static void generate_task(int node_num){
        task.f_c = com.fnl.zkserver.load.task.b * 400;
        task.f_n = Math.random() / 10 * 4 + 0.1;
        task.f_s = Math.random() / 2 + 0.5;
        Random tag = new Random();
        task.n_i = tag.nextInt(node_num);
    }
    public static void set(int node_num){
        generate_node(node_num);
        generate_task(node_num);
    }
}
