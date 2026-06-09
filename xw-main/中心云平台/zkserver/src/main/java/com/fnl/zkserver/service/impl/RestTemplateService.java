package com.fnl.zkserver.service.impl;

import com.fnl.zkserver.service.IRestTemlateService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import java.io.*;
import java.util.HashMap;
import java.util.Map;

@Service
public class RestTemplateService implements IRestTemlateService {

    @Autowired
    RestTemplate restTemplate;

    public Map<String, Object> response;
    public static ResponseEntity<String> result;

    @Override
    public Map<String, Object> test1() {
        // 创建 RestTemplate 对象
        String url = "http://localhost:8081/offload";

        RestTemplate restTemplate = new RestTemplate();

        //发送哈希表
        Map<String, String> map = new HashMap<>();
        map.put("source", "1");

        //发送 POST 请求并获取响应
        response = restTemplate.postForObject(url, map, Map.class);
        // 兼容旧字段：原来这里会塞一个 target（节点标识），现在直接用 offload 的返回字段
        if (response != null) {
            Object nodeName = response.get("nodeName");
            Object nodeIp = response.get("nodeIp");
            response.put("target", nodeName != null ? nodeName : nodeIp);
        }
        return response;
    }

//    @Override
//    public void restart(){
//        get.reset();
////        for(int i = 0; i < 3; i++){
////            int[] port = {30101, 30102, 30103};
////            String url = "http://139.9.116.24:" + port + "/restart";
////            RestTemplate restTemplate = new RestTemplate();
////            Map<String, String> map = new HashMap<>();
////            response = restTemplate.postForObject(url, map, Map.class);
////        }
//        for(int i = 4; i <= 10; i++){
//            String url = "http://" + IP.IP().get("node" + i) + ":8082/restart";
//            RestTemplate restTemplate = new RestTemplate();
//            Map<String, String> map = new HashMap<>();
//            response = restTemplate.postForObject(url, map, Map.class);
//        }
//        get.GetIP();
//    }
    @Override
    public ResponseEntity<String> test2() {
        String target = "http://139.9.116.24:7777";
        String url = target + "/api/stream/predict";
        RestTemplate restTemplate = new RestTemplate();
        //发送图片
        FileInputStream fis = null;
        try {
            fis = new FileInputStream("/root/test/WechatIMG787.jpg");
        } catch (FileNotFoundException e) {
            e.printStackTrace();
        }
        BufferedInputStream bis = new BufferedInputStream(fis);
        ByteArrayOutputStream bos = new ByteArrayOutputStream();
        byte[] buff = new byte[1024];
        int len = 0;
        while (true) {
            try {
                if (!((len = fis.read(buff)) != -1)) break;
            } catch (IOException e) {
                e.printStackTrace();
            }
            bos.write(buff, 0, len);
        }
        // 得到图片的字节数组
        byte[] fileContent = bos.toByteArray();
        //创建请求头
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.APPLICATION_OCTET_STREAM);
        HttpEntity<ByteArrayResource> requestEntity = new HttpEntity<>(new ByteArrayResource(fileContent), headers);
        result = restTemplate.postForEntity(url, requestEntity, String.class);
        return result;
    }
}
