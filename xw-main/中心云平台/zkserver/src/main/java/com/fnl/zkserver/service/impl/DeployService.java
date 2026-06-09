package com.fnl.zkserver.service.impl;

import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import com.fnl.zkserver.Mapper.DeployMapper;
import com.fnl.zkserver.entity.Deploy;
import com.fnl.zkserver.service.IDeployService;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class DeployService extends ServiceImpl<DeployMapper, Deploy> implements IDeployService {

    @Override
    public boolean addDeploy(Deploy deploy) {
        return save(deploy);
    }

    @Override
    public boolean deleteDeploy(Long id) {
        return removeById(id);
    }

    @Override
    public boolean updateDeploy(Deploy deploy) {
        return updateById(deploy);
    }

    @Override
    public Deploy getDeployById(Long id) {
        return getById(id);
    }

    @Override
    public List<Deploy> getAllDeploys() {
        return list();
    }
}
