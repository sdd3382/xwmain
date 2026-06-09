package com.fnl.zkserver.Mapper;

import java.util.HashMap;
import java.util.Map;

public class IP {
    //2:7014 3:7006 1:7013
    private static String env(String key) {
        String value = System.getenv(key);
        if (value == null) {
            return "";
        }
        return value.trim();
    }
    private static Map<String, String> parsePairs(String raw) {
        Map<String, String> result = new HashMap<>();
        if (raw == null || raw.trim().isEmpty()) {
            return result;
        }
        String[] pairs = raw.split(",");
        for (String pair : pairs) {
            String[] kv = pair.trim().split("=", 2);
            if (kv.length == 2 && !kv[0].trim().isEmpty()) {
                result.put(kv[0].trim(), kv[1].trim());
            }
        }
        return result;
    }
    public static Map IP(){
        Map<String, String> IP = new HashMap<>();
        String envIps = env("NODE_IPS");
        if (!envIps.isEmpty()) {
            IP.putAll(parsePairs(envIps));
            return IP;
        }
        IP.put("node1", "10.112.130.111");
        IP.put("node2", "10.112.245.207");
        IP.put("node3", "10.112.245.207");
        IP.put("node4" , "10.112.130.111");
        IP.put("node5" , "10.112.245.207");
        IP.put("node6" , "10.112.245.207");
        IP.put("node7" , "10.112.245.207");
        IP.put("node8" , "10.112.245.207");
        IP.put("node9" , "10.112.245.207");
        IP.put("node10" , "10.112.245.207");
        return IP;
    }

    public static Map Port(){
        Map<String, String> port = new HashMap<>();
        String envPorts = env("NODE_PORTS");
        if (!envPorts.isEmpty()) {
            port.putAll(parsePairs(envPorts));
            return port;
        }
        Map<String, String> ips = IP();
        for (String key : ips.keySet()) {
            port.put(key, ips.get(key) + ":2888:3888");
        }
        return port;
    }
    public static Map Password() {
        Map<String, String> password = new HashMap<>();
        String envPasswords = env("NODE_PASSWORDS");
        if (!envPasswords.isEmpty()) {
            password.putAll(parsePairs(envPasswords));
            return password;
        }
        String defaultPass = env("NODE_PASSWORD");
        if (defaultPass.isEmpty()) {
            defaultPass = "123456";
        }
        Map<String, String> ips = IP();
        for (String key : ips.keySet()) {
            password.put(key, defaultPass);
        }
        return password;
    }
    public static Map Node(){
        Map<String, String> Node = new HashMap<>();
        Map<String, String> ips = IP();
        for (String key : ips.keySet()) {
            Node.put(ips.get(key), key);
        }
        return Node;
    }
    public static Map ID(){
        Map<String, String> ID = new HashMap<>();
        Map<String, String> ips = IP();
        for (String key : ips.keySet()) {
            String nodeId = key.replace("node", "");
            ID.put(ips.get(key), nodeId);
        }
        return ID;
    }
}
