package com.fnl.zkserver.migration;

import java.util.ArrayList;

public class Dijkstra {
    static int[] dijkstra(int nodeNum, int[][] Map, int startPoint, int desPoint) {

        final int INF = Integer.MAX_VALUE;
        int[] dist = new int[nodeNum];
        int[] pre = new int[nodeNum];
        boolean[] isVisible = new boolean[nodeNum];

        //初始化
        for (int i = 0; i < nodeNum; i++) {
            dist[i] = Map[startPoint][i];
            pre[i] = -1;
            isVisible[i] = false;
            if (dist[i] < INF) {
                pre[i] = startPoint;
            }
        }
        isVisible[startPoint] = true;

        //找最近距离，更新距离和先节点
        for (int i = 0; i < nodeNum; i++) {

            int min = INF;
            int k = 0;

            for (int j = 0; j < nodeNum; j++) {
                if (!isVisible[j] && dist[j] < INF) {
                    if (dist[j] < min) {
                        min = dist[j];
                        k = j;
                    }

                }
            }
            isVisible[k] = true;

            //更新距离和先节点
            for (int j = 0; j < nodeNum; j++) {
                if (!isVisible[j] && Map[k][j] < INF) {
                    if (dist[j] > dist[k] + Map[k][j]) {
                        dist[j] = dist[k] + Map[k][j];
                        pre[j] = k;
                    }
                }

            }
        }

        //输出路径
        ArrayList<Integer> road = new ArrayList<>();
        int prenode;
        int pre_idx;

        prenode = desPoint;
        road.add(prenode);
        pre_idx = desPoint;


        while (true) {
            if (prenode != startPoint) {
                prenode = pre[pre_idx];
                road.add(prenode);
                pre_idx = prenode;
            } else {
                break;
            }

        }

        int[] roadLine = new int[road.size()];

        roadLine[0] = startPoint;

        System.out.print("路径：");
        for (int i = road.size() - 1; i >= 0; i--) {
            if (i == 0) {

                System.out.println(road.get(i));
            } else {
                System.out.print(road.get(i) + " --> ");
            }
            roadLine[road.size() - 1 - i] = road.get(i);

        }


        //System.out.println("开销:"+dist[desPoint]);
        return roadLine;
    }
}
