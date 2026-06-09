package com.fnl.zkserver.Util;

import org.apache.poi.ss.usermodel.*;
import org.apache.poi.xssf.usermodel.XSSFCell;
import org.apache.poi.xssf.usermodel.XSSFRow;
import org.apache.poi.xssf.usermodel.XSSFSheet;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileNotFoundException;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class ServiceInfo {
    private static String getServicePath() {
        String path = System.getenv("SERVICE_XLSX");
        if (path == null || path.isEmpty()) {
            path = System.getProperty("user.home") + File.separator + "zkserver" + File.separator + "service.xlsx";
        }
        return path;
    }

    private static XSSFWorkbook loadOrCreateWorkbook() {
        String path = getServicePath();
        File file = new File(path);
        if (!file.exists()) {
            File parent = file.getParentFile();
            if (parent != null && !parent.exists()) {
                parent.mkdirs();
            }
            XSSFWorkbook wb = new XSSFWorkbook();
            XSSFSheet sheet = wb.createSheet("service");
            XSSFRow header = sheet.createRow(0);
            header.createCell(0).setCellValue("name");
            header.createCell(1).setCellValue("ip");
            header.createCell(2).setCellValue("port");
            header.createCell(3).setCellValue("type");
            try (FileOutputStream outputStream = new FileOutputStream(path)) {
                wb.write(outputStream);
            } catch (IOException e) {
                e.printStackTrace();
            }
            return wb;
        }
        try {
            XSSFWorkbook wb = new XSSFWorkbook(new FileInputStream(path));
            if (wb.getNumberOfSheets() == 0) {
                wb.createSheet("service");
            }
            return wb;
        } catch (IOException e) {
            e.printStackTrace();
            XSSFWorkbook wb = new XSSFWorkbook();
            wb.createSheet("service");
            return wb;
        }
    }

    public static void setinfo(Map<String, Object> info){
        XSSFWorkbook xssfWorkbook = loadOrCreateWorkbook();
        XSSFSheet sheet2 = xssfWorkbook.getSheetAt(0);
        //鏇存柊鏉冮噸Excel鍘嗗彶鏁版嵁
        int rownum = sheet2.getLastRowNum() + 1;
        XSSFRow row = sheet2.createRow(rownum);
        for(int i = 0; i < 4; i++){
            XSSFCell cell = row.createCell(i);
            if(i == 0){
                cell.setCellValue(info.get("name").toString());
            }
            if(i == 1){
                cell.setCellValue(info.get("ip").toString());
            }
            if(i == 2){
                cell.setCellValue(info.get("port").toString());
            }
            if(i == 3){
                cell.setCellValue(info.get("type").toString());
            }
        }
        try {
            FileOutputStream outputStream = new FileOutputStream(getServicePath());
            try {
                xssfWorkbook.write(outputStream);
                xssfWorkbook.close();
            } catch (IOException e) {
                e.printStackTrace();
            }
        } catch (FileNotFoundException e) {
            e.printStackTrace();
        }
    }
    public static List serviceinfo(){
        List serviceinfo = new ArrayList();
        XSSFWorkbook xssfWorkbook = loadOrCreateWorkbook();
        XSSFSheet sheet = xssfWorkbook.getSheetAt(0);
        int Row = sheet.getLastRowNum() + 1;
        for(int i = 1; i < Row; i++){
            XSSFRow row = sheet.getRow(i);
            if (row == null) {
                continue;
            }
            Map<String,String> m = new HashMap<String,String>();
            for(int j = 0; j < 4; j++){
                XSSFCell cell = row.getCell(j);
                if (cell == null) {
                    continue;
                }
                if(j == 0){
                    m.put("name", cell.getStringCellValue());
                }
                if(j == 1){
                    m.put("ip", cell.getStringCellValue());
                }
                if(j == 2){
                    m.put("port", cell.getStringCellValue());
                }
                if(j == 3){
                    m.put("type", cell.getStringCellValue());
                }
            }
            if (!m.isEmpty()) {
                serviceinfo.add(m);
            }
        }
        return serviceinfo;
    }
    public static void delete(Map<String, Object> info) {
        //瀹炵幇瀵笶xcel琛ㄦ牸鏁版嵁鐨勫垹闄?
        XSSFWorkbook xssfWorkbook = loadOrCreateWorkbook();
        XSSFSheet sheet = xssfWorkbook.getSheetAt(0);
        int Row = sheet.getLastRowNum() + 1;
        for(int i = 1; i < Row; i++){
            Row row = sheet.getRow(i);
            if (row == null) {
                continue;
            }
            String[] tmp = new String[4];
            for(int j = 0; j < 4; j++){
                Cell cell = row.getCell(j);
                if (cell == null) {
                    tmp[j] = "";
                    continue;
                }
                tmp[j] = cell.getStringCellValue();
            }
            if(tmp[0].equals(info.get("name")) && tmp[1].equals(info.get("ip")) && tmp[2].equals(info.get("port")) && tmp[3].equals(info.get("type"))){
                sheet.removeRow(row);
                sheet.shiftRows(i+1, Row - 1, -1);
            }
        }
        try {
            FileOutputStream outputStream = new FileOutputStream(getServicePath());
            try {
                xssfWorkbook.write(outputStream);
                xssfWorkbook.close();
            } catch (IOException e) {
                e.printStackTrace();
            }
        } catch (FileNotFoundException e) {
            e.printStackTrace();
        }
    }
}
