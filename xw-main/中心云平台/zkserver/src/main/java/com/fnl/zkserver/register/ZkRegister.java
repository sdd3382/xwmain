package com.fnl.zkserver.register;


import com.alibaba.fastjson.JSON;
import com.fnl.zkserver.entity.HostInfo;
import org.apache.zookeeper.*;
import org.apache.zookeeper.data.Stat;
import java.io.IOException;
import java.util.Scanner;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;

public class ZkRegister {
    public static ZooKeeper zooKeeper = null;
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
        final CountDownLatch countDownLatch = new CountDownLatch(1);
        if(zooKeeper != null){
            return ;
        }
        try{
            zooKeeper = new ZooKeeper(connectionStr, timeout, new Watcher() {
                public void process(WatchedEvent event) {
                    //连接成功状态
                    if(event.getState() == Event.KeeperState.SyncConnected){
                        countDownLatch.countDown();
                    }
                }
            });
        } catch (IOException e){
            e.printStackTrace();
        }
        countDownLatch.await();
        if(zooKeeper != null){
            System.out.println("连接成功");
        }
    }
    /*判断节点是否存在，不存在则创建对应节点
    @param node
    @param data
    @throws KeeperException
    @throws InterruptedException
    */
    public static void createIfNotExist(String node, String data, CreateMode createMode) throws KeeperException, InterruptedException{
        Stat exists = zooKeeper.exists(node, true);
        if(exists == null){
            String s = zooKeeper.create(node, data.getBytes(), ZooDefs.Ids.OPEN_ACL_UNSAFE,  createMode);
            if(s != null){
                System.out.println(s+":服务注册成功");
            }
        }
    }
    public static HostInfo getHostInfo(){
        long round = Math.round(Math.random() * 10000);
        return new HostInfo("127.0.0.1", round+"", UUID.randomUUID().toString(), "aaa");
    }

    public static void register(HostInfo hostInfo) throws KeeperException, InterruptedException{
        createIfNotExist("/"+hostInfo.getServiceName(), hostInfo.getServiceName(), CreateMode.PERSISTENT);
        createIfNotExist("/"+hostInfo.getServiceName()+"/"+hostInfo.getPid(), JSON.toJSONString(hostInfo), CreateMode.EPHEMERAL);
    }

    public static void main(String[] args) throws InterruptedException, KeeperException{

        String connectionStr = zkAddr();
        //连接到集群环境
        connect(connectionStr, 5000);
        //获取主机信息，注册到集群中
        register(getHostInfo());
        Scanner scanner = new Scanner(System.in);
        scanner.next();
    }
}
