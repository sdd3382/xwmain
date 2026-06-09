package com.fnl.zkserver.Util;


import com.fnl.zkserver.Mapper.IP;
import org.apache.poi.xssf.usermodel.XSSFCell;
import org.apache.poi.xssf.usermodel.XSSFRow;
import org.apache.poi.xssf.usermodel.XSSFSheet;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestTemplate;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Component
public class NodeType {
    @Value("${feature.leadernode-scheduler.enabled:false}")
    private boolean leaderNodeSchedulerEnabled;

    private static String nodeXlsxPath() {
        String env = System.getenv("NODE_XLSX_PATH");
        if (env != null && !env.trim().isEmpty()) {
            return env.trim();
        }
        return System.getProperty("user.home") + "/zkserver/node.xlsx";
    }
    private static XSSFWorkbook openOrCreateWorkbook(String path) throws IOException {
        File file = new File(path);
        File parent = file.getParentFile();
        if (parent != null && !parent.exists()) {
            parent.mkdirs();
        }
        if (file.exists()) {
            return new XSSFWorkbook(new FileInputStream(file));
        }
        XSSFWorkbook workbook = new XSSFWorkbook();
        workbook.createSheet("node");
        try (FileOutputStream outputStream = new FileOutputStream(file)) {
            workbook.write(outputStream);
        }
        return workbook;
    }

    @Scheduled(cron = "0 0 0/3 * * ?")
    public void leadernode() {
        if (!leaderNodeSchedulerEnabled) {
            return;
        }
        Map<Object, List<String>> send = new HashMap<Object, List<String>>();
        send = get.classification();
        get.reset();
        Map<String, Object> response;
        for (int i = 4; i <= 10; i++) {
            String url = "http://" + IP.IP().get("node" + i) + ":8082/restart";
            RestTemplate restTemplate = new RestTemplate();
            Map<String, String> map = new HashMap<>();
            response = restTemplate.postForObject(url, map, Map.class);
        }
        String[] CtlNode = new String[3];
        CtlNode = get.GetIP();
        XSSFWorkbook xssfWorkbook2 = new XSSFWorkbook();
        try {
            xssfWorkbook2 = openOrCreateWorkbook(nodeXlsxPath());
        } catch (IOException e) {
            e.printStackTrace();
        }
        XSSFSheet sheet2 = xssfWorkbook2.getSheetAt(0);
        if (sheet2 == null) {
            sheet2 = xssfWorkbook2.createSheet("node");
        }
        //更新权重Excel历史数据
        for (int i = 0; i < CtlNode.length; i++) {
            XSSFRow row = sheet2.createRow(i);
            XSSFCell cell = row.createCell(0);
            cell.setCellValue(CtlNode[i]);
        }
        try {
            FileOutputStream outputStream = new FileOutputStream(nodeXlsxPath());
            try {
                xssfWorkbook2.write(outputStream);
                xssfWorkbook2.close();
            } catch (IOException e) {
                e.printStackTrace();
            }
        } catch (FileNotFoundException e) {
            e.printStackTrace();
        }
    }
}
