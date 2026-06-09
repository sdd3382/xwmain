package com.fnl.zkserver.Util;

import org.apache.poi.xssf.usermodel.XSSFRow;
import org.apache.poi.xssf.usermodel.XSSFSheet;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;

import java.io.FileInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

public class GetExcel {

    public static Map<String, Double> GetExcel(){
        XSSFWorkbook xssfWorkbook = new XSSFWorkbook();
        try {
            xssfWorkbook = new XSSFWorkbook(new FileInputStream("/root/test/history_weight.xlsx"));
        } catch (IOException e) {
            e.printStackTrace();
        }
        XSSFSheet sheet = xssfWorkbook.getSheetAt(0);
        int Row = sheet.getLastRowNum();
        XSSFRow history_row = sheet.getRow(Row);
        Map<String, Double> recommand = new HashMap<>();
        recommand.put("a", history_row.getCell(0).getNumericCellValue());
        recommand.put("b", history_row.getCell(1).getNumericCellValue());
        recommand.put("c", history_row.getCell(2).getNumericCellValue());
        recommand.put("d", history_row.getCell(3).getNumericCellValue());
        return recommand;
    }
}
