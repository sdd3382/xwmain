package com.fnl.zkserver.service.impl;

import com.fnl.zkserver.load.generate;
import com.fnl.zkserver.load.load;
import com.fnl.zkserver.service.IOffLoadService;
import com.fnl.zkserver.Util.GetClass;
import com.fnl.zkserver.Util.getIndex;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import java.util.stream.IntStream;

@Service
public class OffLoadService implements IOffLoadService {

    @Override
    public Map<String, String> OffLoad(double a,double b,double c,double d){
        // 候选节点来源：Django 后端真实 edge 节点列表 /node/node/
        // 集群划分来源：/cluster/division/（当前实现为全部归 1 个集群）

        GetClass.getclass();
        GetClass.getCluster();

        Map<String, String> ipToName = GetClass.getEdgeNodes();
        List<String> allIps = new ArrayList<>(ipToName.keySet());
        Collections.sort(allIps);

        // 按 cluster 过滤候选（当前默认取第一个 clusterId；若缺失则使用全部）
        Map<String, String> cluster = GetClass.myCluster;
        final String defaultClusterId =
                (cluster != null && !cluster.isEmpty()) ? cluster.values().iterator().next() : null;

        List<String> candidateIps = allIps;
        if (defaultClusterId != null) {
            List<String> filtered = allIps.stream()
                    .filter(ip -> defaultClusterId.equals(String.valueOf(cluster.get(ip))))
                    .collect(Collectors.toList());
            if (!filtered.isEmpty()) {
                candidateIps = filtered;
            }
        }

        int nodeCount = candidateIps.size();
        if (nodeCount == 0) {
            Map<String, String> empty = new java.util.HashMap<>();
            empty.put("nodeName", "");
            empty.put("nodeIp", "");
            empty.put("aiPredictUrl", "");
            return empty;
        }

        // 将算法内部“节点ID”改为 1..N 的序号，不再依赖 node1..node10
        int[] ids = IntStream.rangeClosed(1, nodeCount).toArray();
        load.node_num = nodeCount;
        load.id = ids;
        load.min = 1;
        load.max = nodeCount;

        load.loadweight[0] = a;
        load.loadweight[1] = b;
        load.loadweight[2] = c;
        load.loadweight[3] = d;

        generate.set(load.node_num);
        double[][] transspeed = load.transspeed(load.node_num);
        int targetId = load.AOS(load.node_num, load.node_num, load.min ,load.max, 5, 0.1, load.node_num, transspeed, load.id);
        int idx = getIndex.GetIndex(ids, targetId);
        if (idx < 0 || idx >= candidateIps.size()) {
            idx = 0;
        }

        String targetIp = candidateIps.get(idx);
        String nodeName = ipToName.getOrDefault(targetIp, "");
        String aiPredictUrl = "http://" + targetIp + ":30094/api/stream/predict";

        Map<String, String> decision = new java.util.HashMap<>();
        decision.put("nodeName", nodeName);
        decision.put("nodeIp", targetIp);
        decision.put("aiPredictUrl", aiPredictUrl);
        return decision;
    }
}
