package com.fnl.zkserver.controller;

import com.fnl.zkserver.Util.GetWeight;
import com.fnl.zkserver.Util.getpicSize;
import com.fnl.zkserver.load.task;
import com.fnl.zkserver.service.impl.OffLoadService;
import org.apache.poi.xssf.usermodel.XSSFRow;
import org.apache.poi.xssf.usermodel.XSSFSheet;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

@CrossOrigin
@RestController
public class OffLoadController {

    @Autowired
    private OffLoadService offLoadService;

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

    @PostMapping({"/weight", "/weight/"})
    public Map<String, Double> getweight(@RequestBody Map<String, Object> list){
        Map<String, Double> map = new HashMap<>();
        int a = Integer.parseInt(String.valueOf(list.get("a")));;
        int b = Integer.parseInt(String.valueOf(list.get("b")));;
        int c = Integer.parseInt(String.valueOf(list.get("c")));;
        int d = Integer.parseInt(String.valueOf(list.get("d")));;
        map = GetWeight.Getweight(a, b, c, d);
        return map;
    }

    @PostMapping({"/leadernode", "/leadernode/"})
    public String[] getleader(){
        String[] node = new String[3];
        XSSFWorkbook xssfWorkbook = new XSSFWorkbook();
        try {
            xssfWorkbook = openOrCreateWorkbook(nodeXlsxPath());
        } catch (IOException e) {
            e.printStackTrace();
        }
        XSSFSheet sheet = xssfWorkbook.getSheetAt(0);
        if (sheet == null) {
            sheet = xssfWorkbook.createSheet("node");
        }
        for(int i = 0; i < 3; i++){
            XSSFRow row = sheet.getRow(i);
            if (row == null || row.getCell(0) == null) {
                node[i] = "";
                continue;
            }
            node[i] = row.getCell(0).toString();
        }
        return node;
    }

    @PostMapping({"/offload", "/offload/"})
    public Map<String, Object> ServiceOffLoad(@RequestBody Map<String, Object> weight){
        double a = Double.parseDouble(weight.get("a").toString());
        double b = Double.parseDouble(weight.get("b").toString());
        double c = Double.parseDouble(weight.get("c").toString());
        double d = Double.parseDouble(weight.get("d").toString());
        double size = Double.parseDouble(weight.get("size").toString());
        task.b = size * 8;
        System.out.println("size:" + size);
        Map<String, String> decision = offLoadService.OffLoad(a, b, c, d);
        Map<String, Object> resp = new HashMap<>();
        resp.putAll(decision);
        resp.put("taskSizeBytes", size);
        return resp;
    }
    @PostMapping({"/TaskSize", "/TaskSize/"})
    public String getSize(){
        String size = String.valueOf(getpicSize.getsize());
        return size + "KB";
    }
}
