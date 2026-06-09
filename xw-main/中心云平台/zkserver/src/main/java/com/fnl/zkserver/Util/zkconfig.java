package com.fnl.zkserver.Util;


import com.fnl.zkserver.Mapper.IP;
import com.jcraft.jsch.*;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

public class zkconfig {


    //修改本地的zoo.cfg文件
    public static void change(int node, int new_node){
        File file = new File("/root/test/zoo.cfg");
        try (FileReader reader = new FileReader(file)) {
            char[] buffer = new char[2048];
            int length = reader.read(buffer);
            String content = new String(buffer, 0, length);
            System.out.println("原始内容：\n" + content);
            // 修改文件内容
            content = content.replaceAll("server." + node + "=" + IP.IP().get("node" + node).toString() + ":2888:3888", "server." + new_node + "=" + IP.IP().get("node" + new_node).toString() + ":2888:3888");
            // 写入修改后的内容
            try (FileWriter writer = new FileWriter(file)) {
                writer.write(content);
                System.out.println("修改后的内容已写入文件");
            } catch (IOException e) {
                e.printStackTrace();
            }
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
    //删除节点
    public static void reduce(int len){
        String path = "/root/test/zoo.cfg";
        try {
            BufferedWriter writer = new BufferedWriter(new FileWriter(path, true));
            List<String> lines = Files.readAllLines(Paths.get(path), StandardCharsets.UTF_8);
            Collections.reverse(lines);
            for (int i = 0; i < len; i++) {
                lines.remove(0);
            }
            Collections.reverse(lines);
            Files.write(Paths.get(path), lines, StandardCharsets.UTF_8);
            writer.close();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    //添加节点
    public static void add(int new_node){
        String path = "/root/test/zoo.cfg";
        try {
            BufferedWriter writer = new BufferedWriter(new FileWriter(path, true));
            writer.write("server." + new_node + "=" + IP.Port().get("node" + new_node).toString() + "\n");
            writer.close();
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
    //上传
    public static void upload(String USERNAME, String PASSWORD, String HOST, int PORT){
        String remoteFilePath = "/root/zookeeper/zk-3.5.7/conf/zoo.cfg";
        String localFilePath = "/root/test/zoo.cfg";

        JSch jsch = new JSch();
        Session session = null;
        ChannelSftp channel = null;

        try {
            // 创建SSH会话
            session = jsch.getSession(USERNAME, HOST, PORT);
            session.setConfig("StrictHostKeyChecking", "no");
            session.setPassword(PASSWORD);
            session.connect();

            // 打开SFTP通道
            channel = (ChannelSftp) session.openChannel("sftp");
            channel.connect();

            // 上传远程文件到服务器
            channel.put(localFilePath, remoteFilePath);

            System.out.println("文件上传已完成！");
        } catch (JSchException | SftpException e) {
            e.printStackTrace();
        } finally {
            // 关闭通道和会话
            if (channel != null) {
                channel.disconnect();
            }
            if (session != null) {
                session.disconnect();
            }
        }
    }
}

