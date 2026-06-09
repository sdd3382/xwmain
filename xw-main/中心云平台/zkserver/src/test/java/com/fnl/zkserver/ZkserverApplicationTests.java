package com.fnl.zkserver;

import org.apache.curator.RetryPolicy;
import org.apache.curator.framework.CuratorFramework;
import org.apache.curator.framework.CuratorFrameworkFactory;
import org.apache.curator.retry.ExponentialBackoffRetry;
import org.junit.After;
import org.junit.Before;
import org.junit.jupiter.api.Test;
//import org.springframework.boot.test.autoconfigure.graphql.GraphQlTest;
import org.springframework.boot.test.context.SpringBootTest;

@SpringBootTest
class ZkserverApplicationTests {

    private CuratorFramework client;
    RetryPolicy retryPolicy = new ExponentialBackoffRetry(3000, 10);


    @Before
    public void testConnect() {
        client = CuratorFrameworkFactory.builder().connectString("10.28.183.62:2181")
            .sessionTimeoutMs(60 * 1000)
            .connectionTimeoutMs(15 * 1000)
                .retryPolicy(retryPolicy)
                .namespace("fnl")
                .build();
        client.start();
        System.out.println("start");

    }


    @Test
    void contextLoads() {
        System.out.println("1111");
    }

    @After
    public void testCreate() throws Exception {
        System.out.println("after");

        String path = client.create().forPath("/app1777");
        System.out.println(path);
    }

}
