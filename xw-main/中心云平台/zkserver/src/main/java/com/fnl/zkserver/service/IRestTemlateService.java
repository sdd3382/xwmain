package com.fnl.zkserver.service;

import org.springframework.http.ResponseEntity;

import java.util.Map;

public interface IRestTemlateService {
    Map<String, Object> test1();

//    void restart();

    ResponseEntity<String> test2();
}
