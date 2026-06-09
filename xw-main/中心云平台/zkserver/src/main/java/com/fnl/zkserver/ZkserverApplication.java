package com.fnl.zkserver;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
@MapperScan({"com.fnl.zkserver.mapper", "com.fnl.zkserver.Mapper"})
public class ZkserverApplication {

    public static void main(String[] args) {
        SpringApplication.run(ZkserverApplication.class, args);
        System.out.println("running");
    }
}
