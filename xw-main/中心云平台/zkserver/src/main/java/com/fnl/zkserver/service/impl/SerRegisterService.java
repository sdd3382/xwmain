package com.fnl.zkserver.service.impl;

import com.fnl.zkserver.entity.HostInfo;
import com.fnl.zkserver.register.ZkRegister;
import com.fnl.zkserver.service.ISerRegisterService;
import org.springframework.stereotype.Service;

@Service
public class SerRegisterService implements ISerRegisterService {
    public HostInfo Register(){
        HostInfo Info = ZkRegister.getHostInfo();
        return Info;
    }
}
