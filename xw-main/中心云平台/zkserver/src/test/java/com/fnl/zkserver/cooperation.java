package com.fnl.zkserver;

import org.apache.curator.RetryPolicy;
import org.apache.curator.framework.CuratorFramework;
import org.apache.curator.framework.CuratorFrameworkFactory;
import org.apache.curator.retry.ExponentialBackoffRetry;
import org.junit.Before;
import org.junit.Test;

import java.util.ArrayList;
import java.util.List;

public class cooperation {

    static double weight1;
    static double weight2;
    static double weight3;


    public static class Node implements Comparable<Node>{
        private String ip;
        private final double weight;
        private double effectiveWeight;
        private double currentWeight;

        public Node(String ip,double weight){


            this.ip = ip;
            this.weight = weight;
            this.effectiveWeight = weight;
            this.currentWeight = weight;
        }

        public Node(String ip, double weight, double effectiveWeight, double currentWeight) {
            this.ip = ip;
            this.weight = weight;
            this.effectiveWeight = effectiveWeight;
            this.currentWeight = currentWeight;
        }

        public String getIp() {
            return ip;
        }

        public void setIp(String ip) {
            this.ip = ip;
        }

        public double getWeight() {
            return weight;
        }

        public double getEffectiveWeight() {
            return effectiveWeight;
        }

        public void setEffectiveWeight(double effectiveWeight) {
            this.effectiveWeight = effectiveWeight;
        }

        public double getCurrentWeight() {
            return currentWeight;
        }

        public void setCurrentWeight(double currentWeight) {
            this.currentWeight = currentWeight;
        }

        @Override
        public int compareTo(Node node) {
            String c1 = String.valueOf(currentWeight);
            return currentWeight > node.currentWeight ? 1 : (c1.equals(node.currentWeight) ? 0 : -1);
        }

        @Override
        public String toString() {
            return "{ip='" + ip + "', weight=" + weight + ", effectiveWeight=" + effectiveWeight + ", currentWeight=" + currentWeight + "}";
        }
    }
    /**
     * 加权轮询算法
     */
    public static class WeightedRoundRobin {

        private static List<Node> nodes = new ArrayList<>();
        // 权重之和
        private static double totalWeight = 0;
        // 准备模拟数据
        static {

            nodes.add(new Node("39.105.211.23",99));
            nodes.add(new Node("47.93.57.119", 98.6));
            nodes.add(new Node("123.57.238.63", 98.4));
            nodes.forEach(node -> totalWeight += node.getEffectiveWeight());
        }

        /**
         * 按照当前权重（currentWeight）最大值获取IP
         * @return Node
         */
        public Node selectNode(){
            if (nodes ==null || nodes.size()<=0) return null;
            if (nodes.size() == 1)  return nodes.get(0);

            Node nodeOfMaxWeight = null; // 保存轮询选中的节点信息
//      之前写错的代码
//      synchronized (nodes){
            synchronized (WeightedRoundRobin.class){
                // 打印信息对象：避免并发时打印出来的信息太乱，不利于观看结果
                StringBuffer sb = new StringBuffer();
                sb.append(Thread.currentThread().getName()+"==加权轮询--[当前资源]值的变化："+printCurrentWeight(nodes));

                // 选出当前权重最大的节点
                Node tempNodeOfMaxWeight = null;
                for (Node node : nodes) {
                    if (tempNodeOfMaxWeight == null)
                        tempNodeOfMaxWeight = node;
                    else
                        tempNodeOfMaxWeight = tempNodeOfMaxWeight.compareTo(node) > 0 ? tempNodeOfMaxWeight : node;
                }
                // 必须new个新的节点实例来保存信息，否则引用指向同一个堆实例，后面的set操作将会修改节点信息
                nodeOfMaxWeight = new Node(tempNodeOfMaxWeight.getIp(),tempNodeOfMaxWeight.getWeight(),tempNodeOfMaxWeight.getEffectiveWeight(),tempNodeOfMaxWeight.getCurrentWeight());

                // 调整当前权重比：按权重（effectiveWeight）的比例进行调整，确保请求分发合理。
                tempNodeOfMaxWeight.setCurrentWeight(tempNodeOfMaxWeight.getCurrentWeight() - totalWeight);
                sb.append(" -> "+printCurrentWeight(nodes));

                nodes.forEach(node -> node.setCurrentWeight(node.getCurrentWeight()+node.getEffectiveWeight()));

                sb.append(" -> "+printCurrentWeight(nodes));
                System.out.println(sb); //打印权重变化过程
            }
            return nodeOfMaxWeight;
        }

        // 格式化打印信息
        private String printCurrentWeight(List<Node> nodes){
            StringBuffer stringBuffer = new StringBuffer("[");
            nodes.forEach(node -> stringBuffer.append(node.getCurrentWeight()+",") );
            return stringBuffer.substring(0, stringBuffer.length() - 1) + "]";
        }

        // 并发测试：两个线程循环获取节点
        public static void main(String[] args){
            Thread thread = new Thread(() -> {
                WeightedRoundRobin weightedRoundRobin1 = new WeightedRoundRobin();
                for(int i=1;i<=totalWeight;i++){
                    Node node = weightedRoundRobin1.selectNode();
                    System.out.println(Thread.currentThread().getName()+"==第"+i+"次轮询选中[当前资源最多]的卫星节点：" + node + "\n");
                }
            });
            thread.start();
            //
            WeightedRoundRobin weightedRoundRobin2 = new WeightedRoundRobin();
            for(int i=1;i<=totalWeight;i++){
                Node node = weightedRoundRobin2.selectNode();
                System.out.println(Thread.currentThread().getName()+"==第"+i+"次轮询选中[当前资源最多]的卫星节点：" + node + "\n");
            }

        }
    }
}
