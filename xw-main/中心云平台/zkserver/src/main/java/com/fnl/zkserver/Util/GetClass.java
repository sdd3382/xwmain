package com.fnl.zkserver.Util;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;


public class GetClass {
    public static String access;
    public static Map<String, String> myCluster = new HashMap<String, String>();
    private static String backendBaseUrl() {
        String env = System.getenv("BACKEND_BASE_URL");
        if (env == null || env.trim().isEmpty()) {
            return "http://10.112.130.111:8000";
        }
        return env.trim();
    }
    private static String joinUrl(String base, String path) {
        String trimmed = base.endsWith("/") ? base.substring(0, base.length() - 1) : base;
        String suffix = path.startsWith("/") ? path : "/" + path;
        return trimmed + suffix;
    }
    private static String backendUser() {
        String env = System.getenv("BACKEND_USER");
        if (env == null || env.trim().isEmpty()) {
            return "root";
        }
        return env.trim();
    }
    private static String backendPass() {
        String env = System.getenv("BACKEND_PASS");
        if (env == null || env.trim().isEmpty()) {
            return "123456";
        }
        return env.trim();
    }
    public static void getclass(){
        //访问10.160.1.200:8000/api/token/获取token
        try {
            // 创建URL对象
            URL url = new URL(joinUrl(backendBaseUrl(), "/api/token/"));

            // 打开HTTP连接
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();

            // 设置请求方法为POST
            conn.setRequestMethod("POST");

            // 添加请求头信息
            conn.setRequestProperty("Content-Type", "application/json");
            conn.setRequestProperty("Accept", "application/json");


            // 构建请求体
            String requestBody = "{\"username\":\"" + backendUser() + "\", \"password\":\"" + backendPass() + "\"}";

            // 启用输出流，发送请求体数据
            conn.setDoOutput(true);
            OutputStream outputStream = conn.getOutputStream();
            outputStream.write(requestBody.getBytes(StandardCharsets.UTF_8));
            outputStream.flush();
            outputStream.close();

            // 发送请求并获取响应码
            int responseCode = conn.getResponseCode();

            if (responseCode == HttpURLConnection.HTTP_OK) {
                // 如果响应码为200，表示请求成功

                // 从连接中获取输入流
                InputStream inputStream = conn.getInputStream();

                // 创建一个 byte 数组来保存从输入流读取的数据
                byte[] buffer = new byte[1024];
                int bytesRead;
                StringBuilder response = new StringBuilder();

                // 读取输入流中的数据
                while ((bytesRead = inputStream.read(buffer)) != -1) {
                    response.append(new String(buffer, 0, bytesRead));
                }

                // 关闭输入流
                inputStream.close();
                // 输出响应的内容
//                System.out.println("Response: " + response.toString());
                // 从响应中获取token
                String token = response.toString();
                ObjectMapper objectMapper = new ObjectMapper();
                try {
                    JsonNode jsonNode = objectMapper.readTree(token);
                    access = jsonNode.get("access").asText();
                } catch (IOException e) {
                    e.printStackTrace();
                }
                // 在此处使用token进行后续操作
                // ...
            } else {
                // 如果响应码不为200，表示请求失败
                System.out.println("HTTP request failed with response code: " + responseCode);
            }

            // 关闭连接
            conn.disconnect();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    /**
     * 获取边缘节点列表（ip -> nodeName），来源为 Django 后端 /node/node/。
     * 注意：该接口在当前项目中返回的是 edge 节点列表。
     */
    public static Map<String, String> getEdgeNodes() {
        if (access == null || access.trim().isEmpty()) {
            getclass();
        }
        Map<String, String> ipToName = new HashMap<>();
        try {
            URL url = new URL(joinUrl(backendBaseUrl(), "/node/node/"));
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            conn.setRequestMethod("GET");
            conn.setRequestProperty("Accept", "application/json");
            conn.setRequestProperty("Authorization", "Bearer " + access);
            int responseCode = conn.getResponseCode();
            if (responseCode != HttpURLConnection.HTTP_OK) {
                return ipToName;
            }
            InputStream inputStream = conn.getInputStream();
            byte[] buffer = new byte[1024];
            int bytesRead;
            StringBuilder response = new StringBuilder();
            while ((bytesRead = inputStream.read(buffer)) != -1) {
                response.append(new String(buffer, 0, bytesRead, StandardCharsets.UTF_8));
            }
            inputStream.close();

            ObjectMapper objectMapper = new ObjectMapper();
            JsonNode jsonNode = objectMapper.readTree(response.toString());
            if (jsonNode.isArray()) {
                for (JsonNode item : jsonNode) {
                    String ip = item.path("ip").asText("");
                    String name = item.path("name").asText("");
                    if (!ip.isEmpty() && !name.isEmpty()) {
                        ipToName.put(ip, name);
                    }
                }
            }
        } catch (Exception ignored) {
            // 返回空映射，由调用方处理
        }
        return ipToName;
    }
    public static void getCluster() {
        //访问

        try {
            // 创建URL对象
            URL url = new URL(joinUrl(backendBaseUrl(), "/cluster/division/"));
            // 打开HTTP连接
            HttpURLConnection conn = (HttpURLConnection) url.openConnection();
            // 设置请求方法为GET
            conn.setRequestMethod("GET");
            // 添加请求头信息
            conn.setRequestProperty("Content-Type", "application/json");
            conn.setRequestProperty("Accept", "application/json");
            conn.setRequestProperty("Authorization", "Bearer " + access);
            // 发送请求并获取响应码
            int responseCode = conn.getResponseCode();
            if (responseCode == HttpURLConnection.HTTP_OK) {
                // 如果响应码为200，表示请求成功
                // 从连接中获取输入流
                InputStream inputStream = conn.getInputStream();
                // 创建一个 byte 数组来保存从输入流读取的数据
                byte[] buffer = new byte[1024];
                int bytesRead;
                StringBuilder response = new StringBuilder();
                // 读取输入流中的数据
                while ((bytesRead = inputStream.read(buffer)) != -1) {
                    response.append(new String(buffer, 0, bytesRead));
                }
                // 关闭输入流
                inputStream.close();
                // 输出响应的内容
                ObjectMapper objectMapper = new ObjectMapper();
                try {
                    JsonNode jsonNode = objectMapper.readTree(response.toString());
                    String jsonNode1 = jsonNode.toString();
//                    System.out.println(jsonNode1);
                    //for循环遍历jsonNode1将数据赋值给Cluster
                    ObjectMapper mapper = new ObjectMapper();
                    Map<String, Object> raw = mapper.readValue(jsonNode1, Map.class);
                    Map<String, String> normalized = new HashMap<>();
                    if (raw != null) {
                        for (Map.Entry<String, Object> entry : raw.entrySet()) {
                            normalized.put(entry.getKey(), String.valueOf(entry.getValue()));
                        }
                    }
                    myCluster = normalized;
                } catch (IOException e) {
                    e.printStackTrace();
                }
                // 在此处使用token进行后续操作
                // ...
            } else {
                // 如果响应码不为200，表示请求失败
                System.out.println("HTTP request failed with response code: " + responseCode);
            }
            // 关闭连接
            conn.disconnect();
        } catch (IOException e) {
            System.out.println(e);
        }
    }
    public static void main(String[] args) {
        getclass();
        getCluster();
        System.out.println(myCluster);
    }
}
