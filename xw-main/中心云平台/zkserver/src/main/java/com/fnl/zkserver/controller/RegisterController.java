package com.fnl.zkserver.controller;

import com.fnl.zkserver.Util.ServiceInfo;
import com.fnl.zkserver.Util.XqcZkSerializer;
import org.I0Itec.zkclient.ZkClient;
import org.apache.zookeeper.*;
import org.springframework.web.bind.annotation.*;


import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import static com.fnl.zkserver.Util.ServiceInfo.delete;
import static com.fnl.zkserver.Util.ServiceInfo.setinfo;

@CrossOrigin
@RestController
public class RegisterController {

    private static String zkAddr() {
        String addr = System.getenv("ZK_ADDR");
        if (addr == null || addr.isEmpty()) {
            addr = System.getenv("ZK_CONNECT");
        }
        if (addr == null || addr.isEmpty()) {
            addr = "10.112.245.207:2181";
        }
        return addr;
    }



    @PostMapping("/register")
    public List ServiceRegister(@RequestBody Map<String, Object> info){
        String connectionStr = zkAddr();
        ZkClient zkClient = new ZkClient(connectionStr, 48000);
        zkClient.setZkSerializer(new XqcZkSerializer());
        try {
            zkClient.create("/application"+"/"+info.get("name"), info.get("name"), CreateMode.PERSISTENT);
            zkClient.create("/application/name/ip", info.get("ip"), CreateMode.PERSISTENT);
            zkClient.create("/application/name/port", info.get("port"), CreateMode.PERSISTENT);
            zkClient.create("/application/name/type", info.get("type"), CreateMode.PERSISTENT);
        } catch (Exception e) {
            e.printStackTrace();
        }
        setinfo(info);
        List serviceinfo = new ArrayList();
        serviceinfo = ServiceInfo.serviceinfo();
        return serviceinfo;
    }

    @PostMapping("/delete")
    public String ServiceDelete(@RequestBody Map<String, Object> info){
        delete(info);
        ZooKeeper client;
        String connectionStr = zkAddr();
        try {
            client = new ZooKeeper(connectionStr, 48000, new Watcher() {
                @Override
                public void process(WatchedEvent watchedEvent) {
                }
            }
            );
        } catch (IOException e) {
            e.printStackTrace();
            return "failed";
        }
        try {
            client.delete("/application"+"/"+info.get("name")+"/ip", -1);
            client.delete("/application"+"/"+info.get("name")+"/port", -1);
            client.delete("/application"+"/"+info.get("name")+"/type", -1);
            client.delete("/application"+"/"+info.get("name"), -1);
        } catch (InterruptedException e) {
            e.printStackTrace();
        } catch (KeeperException e) {
            e.printStackTrace();
        }
        return "删除成功";
    }
    @PostMapping("/update")
    public List update(){
        List serviceinfo = new ArrayList();
        serviceinfo = ServiceInfo.serviceinfo();
        return serviceinfo;
    }
}
