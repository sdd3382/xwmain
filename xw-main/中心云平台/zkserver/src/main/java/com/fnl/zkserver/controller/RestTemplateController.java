package com.fnl.zkserver.controller;

import com.fnl.zkserver.service.impl.GetsizeService;
import com.fnl.zkserver.service.impl.RestTemplateService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import java.util.Map;

@CrossOrigin
@RestController
public class RestTemplateController {

    public static String source;

    @Autowired
    private RestTemplateService restTemplateService;

    @Autowired
    private GetsizeService getsizeService;

    @PostMapping("/PostRequest")
    public String PostRequest(){
        restTemplateService.test1();
        Map<String, Object> result = restTemplateService.response;
        return "接受请求";
    }

    @PostMapping("/GetRequest")
    public String GetRequest(@RequestParam Map<String,String> map) {
        source = map.get("source");
        return source;
    }

    @PostMapping("/Getsize")
    public String Getsize(){
        return getsizeService.Getsize()+"KB";
    }

    @RequestMapping(value = "/uploadImg")
    @ResponseBody
    public String uploadImg() {
        ResponseEntity<String> result = restTemplateService.test2();
        return "成功"+ '\n' + result;
    }
}
