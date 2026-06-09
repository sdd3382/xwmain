package com.fnl.zkserver.Util;

import java.io.File;
import java.io.FileNotFoundException;
import java.io.IOException;

public class getpicSize {

    public static double getsize(){
        File picture = new File("/Users/amethystlikeu/Downloads/星网/轻量化星载边缘云平台/开发/zkserver/WechatIMG787.jpg");
        Float picSize = Float.valueOf(String.format("%.1f",picture.length()/1024.0));
        return picSize;
    }
}
