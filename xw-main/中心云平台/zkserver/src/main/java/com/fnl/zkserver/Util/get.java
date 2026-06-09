package com.fnl.zkserver.Util;


import com.fnl.zkserver.Mapper.IP;
import com.jcraft.jsch.ChannelExec;
import com.jcraft.jsch.JSch;
import com.jcraft.jsch.JSchException;
import com.jcraft.jsch.Session;
import org.springframework.web.client.RestTemplate;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class get {

    public static String exec(String host,String user,String psw,int port,String command){
        String result="";
        Session session =null;
        ChannelExec openChannel =null;
        try {
            JSch jsch=new JSch();
            session = jsch.getSession(user, host, port);
            java.util.Properties config = new java.util.Properties();
            config.put("StrictHostKeyChecking", "no");
            session.setConfig(config);
            session.setPassword(psw);
            session.connect();
            openChannel = (ChannelExec) session.openChannel("exec");
            openChannel.setCommand(command);
            openChannel.connect();
            InputStream in = openChannel.getInputStream();
            BufferedReader reader = new BufferedReader(new InputStreamReader(in));
            String buf = null;
            while ((buf = reader.readLine()) != null) {
                result+= new String(buf.getBytes("gbk"),"UTF-8")+"    <br>\r\n";
            }
        } catch (JSchException | IOException e) {
            result+=e.getMessage();
        }finally{
            if(openChannel!=null&&!openChannel.isClosed()){
                openChannel.disconnect();
            }
            if(session!=null&&session.isConnected()){
                session.disconnect();
            }
        }
        return result;
    }
    public static String[] GetIP() {
        Map<Object, List<String>> send = new HashMap<Object, List<String>>();
        String[] CtlNode = new String[3];
        send = classification();
        CtlNode[0] = "node1";
        String[] host2 = send.get(2).toArray(new String[send.get(2).size()]);
        String[] exec2 = new String[host2.length];
        for(int i = 0; i < host2.length; i++){
            exec2[i] = exec(host2[i], "root", "123456", 22, "cat /root/zookeeper/output.txt");
            Pattern pattern = Pattern.compile("Mode: (.+)");
            Matcher matcher = pattern.matcher(exec2[i]);
            if(matcher.find()){
                String mode = matcher.group(1).substring(0, 6);
                if(mode.equals("leader")){
                    CtlNode[1] = IP.Node().get(host2[i]).toString();
                    break;
                }
            }
        }
        String[] host3 = send.get(3).toArray(new String[send.get(3).size()]);
        String[] exec3 = new String[host3.length];
        for(int i = 0; i < host3.length; i++){
            exec3[i] = exec(host3[i], "root", "123456", 22, "cat /root/zookeeper/output.txt");
            Pattern pattern = Pattern.compile("Mode: (.+)");
            Matcher matcher = pattern.matcher(exec3[i]);
            if(matcher.find()){
                String mode = matcher.group(1).substring(0, 6);
                if(mode.equals("leader")){
                    CtlNode[2] = IP.Node().get(host3[i]).toString();
                    break;
                }
            }
        }
        return CtlNode;
    }
    public static Map classification(){
        Map<Object, List<String>> send = new HashMap<Object, List<String>>();
        GetClass.getclass();
        GetClass.getCluster();
        Map<String, String> myCluster = new HashMap<String, String>();
        myCluster = GetClass.myCluster;
        for (String key : myCluster.keySet()){
            Object value = myCluster.get(key);//获取value
            if (send.containsKey(value)) {  //send有相同的值时
                List<String> list = send.get(value);
                list.add(key);  //list增加当前规则的玩家
            } else {  //send没有相同的值时  new 一个新的
                List<String> list = new ArrayList<String>();
                list.add(key);
                send.put(value, list);  //将规则设为key值
            }
        }
        return send;
    }

    public static void reset() {
        Map<Object, List<String>> send = new HashMap<Object, List<String>>();
        send = classification();
        String[] host2 = send.get(2).toArray(new String[send.get(2).size()]);
        int[] node2 = new int[host2.length];
        for (int i = 0; i < host2.length; i++) {
            if(IP.Node().get(host2[i]).toString().length() > 5){
                node2[i] = 10;
            }else {
                node2[i] = Integer.parseInt(IP.Node().get(host2[i]).toString().substring(4, 5));
            }
        }
        for(int i = 0; i < node2.length; i++){
            zkconfig.add(node2[i]);
        }
        for (int i = 0; i < host2.length; i++) {
            zkconfig.upload("root", "123456", host2[i], 22);
        }
        String[] host3 = send.get(3).toArray(new String[send.get(3).size()]);
        int[] node3 = new int[host3.length];
        for (int i = 0; i < host3.length; i++) {
            if(IP.Node().get(host3[i]).toString().length() > 5){
                node3[i] = 10;
            }else {
                node3[i] = Integer.parseInt(IP.Node().get(host3[i]).toString().substring(4, 5));
            }
        }
        zkconfig.reduce(node2.length);
        for(int i = 0; i < node3.length; i++){
            zkconfig.add(node3[i]);
        }
        for (int i = 0; i < host3.length; i++) {
            zkconfig.upload("root", "123456", host3[i], 22);
        }
        zkconfig.reduce(node3.length);
    }

    public static void main(String[] args) {
        reset();
        Map<String, Object> response;
        for(int i = 4; i <= 10; i++){
            String url = "http://" + IP.IP().get("node" + i) + ":8082/restart";
            RestTemplate restTemplate = new RestTemplate();
            Map<String, String> map = new HashMap<>();
            response = restTemplate.postForObject(url, map, Map.class);
        }
        try {
            Thread.sleep(5000);
        } catch (InterruptedException e) {
            e.printStackTrace();
        }
        String[] CtlNode = new String[3];
        CtlNode = GetIP();
        System.out.println(CtlNode[0]);
        System.out.println(CtlNode[1]);
        System.out.println(CtlNode[2]);
    }
}