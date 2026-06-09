package com.fnl.zkserver.service.impl;

import com.fnl.zkserver.service.IZkService;
import org.apache.zookeeper.*;

import org.springframework.stereotype.Service;
import com.fnl.zkserver.load.LinuxStateForShell;

import org.apache.zookeeper.CreateMode;

import java.io.IOException;
import java.util.Map;
import java.util.Scanner;

@Service
public class ZkService implements IZkService {

    static double weight1;
    static double weight2;
    static double weight3;


    @Override
    public String zk() {

        return null;
    }
    public static final String CPU_MEM_SHELL = "top -b -n 1";
    public static final String FILES_SHELL = "null";
    public static final String[] COMMANDS = {CPU_MEM_SHELL, FILES_SHELL};
    public static final String LINE_SEPARATOR = System.getProperty("line.separator");

    public static String cpu1;
    public static String cpu2;
    public static String cpu3;

    public static class zkClient {
        private static ZooKeeper zkClient;
        // 注意：逗号左右不能有空格
        private String connectString = "139.9.116.24:7011,139.9.116.24:7010,139.9.116.24:7012";
        private int sessionTimeout = 2000;

        public void init() throws IOException {

            zkClient = new ZooKeeper(connectString, sessionTimeout, new Watcher() {
                @Override
                public void process(WatchedEvent watchedEvent) {

                }
            });
        }


        public void create() throws KeeperException, InterruptedException {
            String nodeCreated = zkClient.create("/test", "cpu".getBytes(), ZooDefs.Ids.OPEN_ACL_UNSAFE, CreateMode.PERSISTENT);
        }


        public static void setData(String path, String data) throws Exception{
            zkClient.setData(path, data.getBytes(), -1);
        }
    }

    public static void main(String[] args) throws Exception {

        StringHandling sh = new StringHandling();

        LinuxStateForShell s = new LinuxStateForShell();
        Map<String, String> result1 = s.runDistanceShell(COMMANDS,"root","fnl123456","139.9.116.24", 7013);
        System.out.println("node1的" + disposeResultMessage(result1));
        cpu1 = sh.processString(disposeResultMessage(result1));

        Map<String, String> result2 = s.runDistanceShell(COMMANDS,"root","fnl123456","139.9.116.24", 7014);
        System.out.println("node2的" + disposeResultMessage(result2));
        cpu2 = sh.processString(disposeResultMessage(result2));

        Map<String, String> result3 = s.runDistanceShell(COMMANDS,"root","fnl123456","139.9.116.24", 7002);
        System.out.println("node3的" + disposeResultMessage(result3));
        cpu3 = sh.processString(disposeResultMessage(result3));
    }
    public static String disposeResultMessage(Map<String, String> result) {

        StringBuilder buffer = new StringBuilder();

        for (String command : COMMANDS) {
            String commandResult = result.get(command);
            if (null == commandResult) continue;
            if (command.equals(CPU_MEM_SHELL)) {
                String[] strings = commandResult.split(LINE_SEPARATOR);
                //将返回结果按换行符分割
                for (String line : strings) {
                    line = line.toUpperCase();//转大写处理

                    //处理CPU Cpu(s)
                    if (line.startsWith("%CPU(S):")) {
                        String cpuStr = "CPU 用户使用占有率:";
                        try {
                            cpuStr += line.split(":")[1].split(",")[0].replace("US", "");
                        } catch (Exception e) {
                            e.printStackTrace();
                            cpuStr += "计算过程出错";
                        }
                        buffer.append(cpuStr+"%").append(LINE_SEPARATOR);
                    }
                }
            }
            else {
                continue;
            }
        }
        return buffer.toString();
    }

    public static class StringHandling {

        public String processString(String string)
        {
            Scanner st = new Scanner(string);
            while (!st.hasNextDouble())
            {
                st.next();
            }
            double value = st.nextDouble();
            return String.valueOf(value);
        }
    }
}
