package com.fnl.zkserver.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.fnl.zkserver.entity.Deploy;

import java.util.List;

public interface IDeployService extends IService<Deploy> {
    boolean addDeploy(Deploy deploy);
    boolean deleteDeploy(Long id);
    boolean updateDeploy(Deploy deploy);
    Deploy getDeployById(Long id);
    List<Deploy> getAllDeploys();
}
