package com.fnl.zkserver.controller;

import com.fnl.zkserver.entity.Deploy;
import com.fnl.zkserver.service.IDeployService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

@CrossOrigin
@RestController
@RequestMapping("/deploy")
public class DeployController {

    @Autowired
    private IDeployService deployService;

    @PostMapping("/add")
    public Map<String, Object> addDeploy(@RequestBody Deploy deploy) {
        Map<String, Object> result = new HashMap<>();
        boolean success = deployService.addDeploy(deploy);
        result.put("success", success);
        result.put("message", success ? "添加成功" : "添加失败");
        return result;
    }

    @DeleteMapping("/delete/{id}")
    public Map<String, Object> deleteDeploy(@PathVariable Long id) {
        Map<String, Object> result = new HashMap<>();
        boolean success = deployService.deleteDeploy(id);
        result.put("success", success);
        result.put("message", success ? "删除成功" : "删除失败");
        return result;
    }

    @PutMapping("/update")
    public Map<String, Object> updateDeploy(@RequestBody Deploy deploy) {
        Map<String, Object> result = new HashMap<>();
        boolean success = deployService.updateDeploy(deploy);
        result.put("success", success);
        result.put("message", success ? "更新成功" : "更新失败");
        return result;
    }

    @GetMapping("/get/{id}")
    public Map<String, Object> getDeployById(@PathVariable Long id) {
        Map<String, Object> result = new HashMap<>();
        Deploy deploy = deployService.getDeployById(id);
        if (deploy != null) {
            result.put("success", true);
            result.put("data", deploy);
        } else {
            result.put("success", false);
            result.put("message", "未找到该记录");
        }
        return result;
    }

    @GetMapping("/list")
    public Map<String, Object> getAllDeploys() {
        Map<String, Object> result = new HashMap<>();
        List<Deploy> deploys = deployService.getAllDeploys();
        result.put("success", true);
        result.put("data", deploys);
        return result;
    }
}
