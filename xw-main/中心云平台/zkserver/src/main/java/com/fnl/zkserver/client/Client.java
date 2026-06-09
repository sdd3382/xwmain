package com.fnl.zkserver.client;

import org.apache.zookeeper.KeeperException;
import org.apache.zookeeper.WatchedEvent;
import org.apache.zookeeper.Watcher;
import org.apache.zookeeper.ZooKeeper;
import org.apache.zookeeper.data.Stat;
import org.springframework.stereotype.Service;


import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Scanner;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;

public class Client implements Watcher{
    public static ZooKeeper zooKeeper = null;
    static final CountDownLatch countDownLatch = new CountDownLatch(1);
    static Map<String, List<String>> services = new ConcurrentHashMap();
    private static String zkAddr() {
        String env = System.getenv("ZK_ADDR");
        if (env != null && !env.trim().isEmpty()) {
            return env.trim();
        }
        env = System.getenv("ZK_CONNECT");
        if (env != null && !env.trim().isEmpty()) {
            return env.trim();
        }
        return "10.112.245.207:2181";
    }
    public static void connect(String connectionStr, int timeout) throws InterruptedException{
        if(zooKeeper != null){
            return ;
        }
        try{
            zooKeeper = new ZooKeeper(connectionStr, timeout, new Client());
        } catch (IOException e){
            e.printStackTrace();
        }
        countDownLatch.await();
        if(zooKeeper != null){
            System.out.println("连接成功");
        }
    }

    @Override
    public void process(WatchedEvent event){
        if(event.getState() == Event.KeeperState.SyncConnected){
            if(event.getType() == Event.EventType.None && null == event.getPath()){
                countDownLatch.countDown();
            }else if(event.getType() == Event.EventType.NodeChildrenChanged){
                try{
                    serviceLoader(event.getPath(), null);
                }catch (KeeperException e){
                    e.printStackTrace();
                }catch (InterruptedException e){
                    e.printStackTrace();
                }
            }
        }
    }
    public synchronized static void serviceLoader(String node, List<String> children) throws KeeperException, InterruptedException{
        services.clear();
        if(children == null || children.size() == 0){
            System.out.println("服务更新：");
            children = zooKeeper.getChildren(node, true);
        }
        List<String> hostInfos = new ArrayList<>();
        for(int i = 0; i < children.size(); i++){
            String childNode = children.get(i);
            Stat stat = new Stat();
            byte[] data = zooKeeper.getData(node+"/"+childNode, false, stat);
            String text = new String(data);
            System.out.println("stat: "+stat.getCtime());
            hostInfos.add(text);
        }
        services.put(node, hostInfos);
        print();
    }

    public static void print(){
        System.out.println("服务列表：");
        services.forEach((k,v)->{
            v.forEach(item->{
                System.out.println("ServiceInfo："+item+"\n");
            });
        });
    }

    public static void main(String[] args) throws InterruptedException, KeeperException{
        String node = "/application";
        connect(zkAddr(), 5000);
        List<String> children = zooKeeper.getChildren(node, true);
        serviceLoader(node, children);
        Scanner scanner = new Scanner(System.in);
        String next = scanner.next();
        while (!next.equals("0")){
            print();
            next = scanner.next();
        }
    }
}
