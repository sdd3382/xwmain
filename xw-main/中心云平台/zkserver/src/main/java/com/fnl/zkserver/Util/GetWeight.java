package com.fnl.zkserver.Util;

import com.fnl.zkserver.algorithm.AHPAlgorithm;
import org.apache.poi.xssf.usermodel.XSSFRow;
import org.apache.poi.xssf.usermodel.XSSFSheet;
import org.apache.poi.xssf.usermodel.XSSFWorkbook;

import java.io.FileInputStream;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;
import java.util.Random;

public class GetWeight {
    public static Map<String, Double> Getweight(int a, int b, int c, int d){
        double[] weight = new double[4];
        Random random = new Random();
        int[] in = new int[4];
        in[0] = a;
        in[1] = b;
        in[2] = c;
        in[3] = d;
        if(a == 0 && b == 0 && c == 0 && d == 0) {
            weight = AHPAlgorithm.get();
        }
        if(a == 0 && b == 0 && c == 0 && d == 1){
            weight[0] = random.nextDouble() / 10;
            weight[1] = random.nextDouble() / 10;
            weight[2] = random.nextDouble() / 10;
            weight[3] = 1 - weight[0] - weight[1] - weight[2];
        }
        if(a == 0 && b == 0 && c == 1 && d == 0){
            weight[0] = random.nextDouble() / 10;
            weight[1] = random.nextDouble() / 10;
            weight[3] = random.nextDouble() / 10;
            weight[2] = 1 - weight[0] - weight[1] - weight[3];
        }
        if(a == 0 && b == 1 && c == 0 && d == 0){
            weight[0] = random.nextDouble() / 10;
            weight[2] = random.nextDouble() / 10;
            weight[3] = random.nextDouble() / 10;
            weight[1] = 1 - weight[0] - weight[2] - weight[3];
        }
        if(a == 1 && b == 0 && c == 0 && d == 0){
            weight[1] = random.nextDouble() / 10;
            weight[2] = random.nextDouble() / 10;
            weight[3] = random.nextDouble() / 10;
            weight[0] = 1 - weight[1] - weight[2] - weight[3];
        }
        if(a == 0 && b == 0 && c == 1 && d == 1){
            weight[0] = random.nextDouble() / 10;
            weight[1] = random.nextDouble() / 10;
            weight[2] = random.nextDouble() / 10 + 0.3;
            weight[3] = 1 - weight[0] - weight[1] - weight[2];
        }
        if(a == 0 && b == 1 && c == 0 && d == 1){
            weight[0] = random.nextDouble() / 10;
            weight[1] = random.nextDouble() / 10 + 0.3;
            weight[2] = random.nextDouble() / 10 ;
            weight[3] = 1 - weight[0] - weight[1] - weight[2];
        }
        if(a == 1 && b == 0 && c == 0 && d == 1){
            weight[0] = random.nextDouble() / 10 + 0.3;
            weight[1] = random.nextDouble() / 10;
            weight[2] = random.nextDouble() / 10 ;
            weight[3] = 1 - weight[0] - weight[1] - weight[2];
        }
        if(a == 1 && b == 0 && c == 1 && d == 0){
            weight[0] = random.nextDouble() / 10 + 0.3;
            weight[1] = random.nextDouble() / 10;
            weight[3] = random.nextDouble() / 10 ;
            weight[2] = 1 - weight[0] - weight[1] - weight[3];
        }
        if(a == 1 && b == 1 && c == 0 && d == 0){
            weight[0] = random.nextDouble() / 10 + 0.3;
            weight[2] = random.nextDouble() / 10;
            weight[3] = random.nextDouble() / 10 ;
            weight[1] = 1 - weight[0] - weight[2] - weight[3];
        }
        if(a == 0 && b == 1 && c == 1 && d == 0){
            weight[0] = random.nextDouble() / 10;
            weight[1] = random.nextDouble() / 10 + 0.3;
            weight[3] = random.nextDouble() / 10 ;
            weight[2] = 1 - weight[0] - weight[1] - weight[3];
        }
        if(a == 0 && b == 1 && c == 1 && d == 1){
            weight[0] = random.nextDouble() / 10;
            weight[1] = random.nextDouble() / 10 + 0.3;
            weight[2] = random.nextDouble() / 10 + 0.3;
            weight[3] = 1 - weight[0] - weight[1] - weight[2];
        }
        if(a == 1 && b == 0 && c == 1 && d == 1){
            weight[0] = random.nextDouble() / 10 + 0.3;
            weight[1] = random.nextDouble() / 10;
            weight[2] = random.nextDouble() / 10 + 0.3;
            weight[3] = 1 - weight[0] - weight[1] - weight[2];
        }
        if(a == 1 && b == 1 && c == 1 && d == 0){
            weight[0] = random.nextDouble() / 10 + 0.3;
            weight[1] = random.nextDouble() / 10 + 0.3;
            weight[2] = random.nextDouble() / 10;
            weight[3] = 1 - weight[0] - weight[1] - weight[2];
        }
        if(a == 1 && b == 1 && c == 1 && d == 1){
            weight = AHPAlgorithm.get();
        }
        Map<String, Double> map = new HashMap<>();
        for(int i = 0; i < 4; i++){
            weight[i] = Double.valueOf(String.valueOf(weight[i]).substring(0,4));
        }
        map.put("a", weight[0]);
        map.put("b", weight[1]);
        map.put("c", weight[2]);
        map.put("d", weight[3]);
        return map;
    }
}
