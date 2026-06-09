package com.fnl.zkserver.controller;

import com.fnl.zkserver.migration.Migration;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@CrossOrigin
@RestController
public class MigrationController {

    @PostMapping("/migration")
    public Map<String, String> mgr() {
        int[] tmp = Migration.MGR();
        int[] desSatAndRoad = new int[tmp.length];
        for(int i = 0; i < tmp.length; i++){
            desSatAndRoad[i] = tmp[i] + 1;
        }
        int sourcePoint= desSatAndRoad[1] ;
        int desPoint=desSatAndRoad[0] ;
        String roadLine="";

        if(sourcePoint==desPoint){
            roadLine="无需迁移";
        }else {
            for (int i = 1; i < desSatAndRoad.length; i++) {
                if(i==desSatAndRoad.length-1){
                    roadLine+="node"+desSatAndRoad[i];
                }else {
                    roadLine+="node"+desSatAndRoad[i]+"->";
                }
            }
        }
        Map<String, String> result = new HashMap<>();
        result.put("sourcenode", "node" + sourcePoint);
        result.put("destinationnode", "node" + desPoint);
        result.put("route", roadLine);
        return result;
    }
}
