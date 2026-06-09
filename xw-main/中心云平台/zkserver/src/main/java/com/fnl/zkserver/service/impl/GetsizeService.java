package com.fnl.zkserver.service.impl;

import com.fnl.zkserver.service.IGetsizeService;
import org.springframework.stereotype.Service;

import java.io.File;

@Service
public class GetsizeService implements IGetsizeService {

    public static Float picSize;

    @Override
    public Float Getsize() {
        File picture = new File("/root/test/WechatIMG787.jpg");
        picSize = Float.valueOf(String.format("%.1f",picture.length()/1024.0));
        return picSize;
    }
}
