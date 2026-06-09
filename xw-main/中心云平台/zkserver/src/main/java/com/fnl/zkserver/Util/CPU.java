package com.fnl.zkserver.Util;


import com.fnl.zkserver.load.WriteCPU;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
@Slf4j
public class CPU {
    @Value("${feature.cpu-scheduler.enabled:false}")
    private boolean cpuSchedulerEnabled;

    @Scheduled(cron = "0 0/1 * * * ?")
    public void getCPU() {
        if (!cpuSchedulerEnabled) {
            return;
        }
        for (int i = 0; i < 5; i++) {
            WriteCPU.writeCPU();
        }
    }
}
