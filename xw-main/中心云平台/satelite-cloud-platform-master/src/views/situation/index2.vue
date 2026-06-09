<template>
  <scale-box :wrapper-color="'#1C1C1C'" @scale-change="scaleChange">
    <div class="container">
      <img src="~@/assets/situation/header.png" class="bigTitle" />
      <p class="mainTitle">资源管控软件</p>
      <p class="time">
        {{ year }}年{{ month }}月{{ day }}日&nbsp;{{ hour }}:{{ mint }}&nbsp;{{
          week
        }}
      </p>
      <p class="router" @click="System">进入系统</p>

      <img src="~@/assets/situation2/module_title.png" class="title" />
      <p class="equipmentTitle">设备统计</p>
      <div class="equipment">
        <img src="~@/assets/situation2/img_ggjd.png" class="ggjd" />
        <div class="nodeStat cloudNodeStat">
          <p class="nodeStatNum">
            {{ CloudNodeNum }}<span class="nodeStatUnit">个</span>
          </p>
          <p class="nodeStatText">骨干节点设备</p>
        </div>
        <img src="~@/assets/situation2/img_byjd.png" class="byjd" />
        <div class="nodeStat edgeNodeStat">
          <p class="nodeStatNum">
            {{ EdgeNodeNum }}<span class="nodeStatUnit">个</span>
          </p>
          <p class="nodeStatText">边缘节点设备</p>
        </div>
      </div>

      <img src="~@/assets/situation2/module_title.png" class="title2" />
      <p class="WarningTitle">链路流量统计</p>
      <div class="background2">
        <div class="WarningFlowList">
          <div
            v-for="(item, idx) in linkFlowMockList"
            :key="item.name"
            class="WarningFlowItem"
          >
            <p class="WarningFlowName">{{ item.name }}</p>
            <div class="WarningFlowBarWrap">
              <div
                class="WarningFlowBarValue"
                :class="{
                  warningTopBar: idx === 0,
                  warningSecondBar: idx === 1,
                  warningBlueBar: idx >= 2,
                }"
                :style="{ width: item.percent + '%' }"
              />
            </div>
            <p class="WarningFlowSpeed">
              <span
                class="WarningFlowSpeedNum"
                :class="{
                  warningTopSpeed: idx === 0,
                  warningSecondSpeed: idx === 1,
                  warningBlueSpeed: idx >= 2,
                }"
                >{{ item.speed }}</span
              ><span class="WarningFlowSpeedUnit">Gbps</span>
            </p>
          </div>
        </div>
      </div>

      <img src="~@/assets/situation2/module_title.png" class="title3" />
      <p class="ResourceTitle">设备资源统计</p>
      <div class="background3">
        <div class="Resource">
          <div
            id="myChart2"
            style="width: 481px; height: 260px; float: left; zoom: 1"
          />
        </div>
      </div>

      <img src="~@/assets/situation2/module_title_long.png" class="title4" />
      <p class="HealthTitle">设备列表</p>
      <div class="background4">
        <div class="Health">
          <div class="deviceListTable">
            <div class="deviceListHead">
              <span>设备名称</span>
              <span>节点域</span>
              <span>状态</span>
              <span>管理地址</span>
              <span>创建时间</span>
            </div>
            <div
              v-for="item in deviceListMock"
              :key="item.id"
              class="deviceListRow"
            >
              <span>{{ item.name }}</span>
              <span
                :class="item.category === 'cloud' ? 'domainCore' : 'domainEdge'"
                >{{ item.category }}</span
              >
              <span>{{ item.status }}</span>
              <span>{{ item.ip }}</span>
              <span>{{ item.creationTimestamp }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- <img src="~@/assets/situation/title.png" class="title5" />
      <p class="ApplicationTitle">应用健康</p>
      <div class="background5">
        <div class="Application">
          <div
            id="myChart4"
            style="width: 400px; height: 230px; float: left; zoom: 1"
          />
        </div>
      </div> -->

      <img src="~@/assets/situation2/module_title.png" class="title6" />
      <p class="LoadTitle">业务时延统计</p>
      <div class="background8">
        <div class="LoadLatency">
          <div
            id="myChart6"
            style="width: 400px; height: 260px; float: left; zoom: 1"
          />
        </div>
      </div>
      <!-- <p class="LoadFont">资源池</p> -->

      <div class="routerTriangle">
        <svg class="routerLinksLayer" viewBox="0 0 560 320" preserveAspectRatio="none">
          <line
            v-for="line in routerLinkLines"
            :key="line.id"
            :x1="line.x1"
            :y1="line.y1"
            :x2="line.x2"
            :y2="line.y2"
            class="routerLinkLine"
          />
          <text
            v-for="line in routerLinkLines"
            :key="`${line.id}-delay`"
            :x="line.mx"
            :y="line.my"
            class="routerLinkDelay"
          >
            {{ line.delayText }}
          </text>
        </svg>
        <img src="~@/assets/situation2/Home_Router.svg" class="routerNode routerNodeTop" />
        <p class="routerNodeLabel routerNodeLabelTop">dep-center</p>
        <img src="~@/assets/situation2/Home_Router.svg" class="routerNode routerNodeLeft" />
        <p class="routerNodeLabel routerNodeLabelLeft">dep-edge1</p>
        <img src="~@/assets/situation2/Home_Router.svg" class="routerNode routerNodeRight" />
        <p class="routerNodeLabel routerNodeLabelRight">dep-edge2</p>
      </div>

      <!-- <img src="~@/assets/situation2/module_title.png" class="title8" />
      <p class="TrafficTitle">业务流量统计</p>
      <div class="background6">
        <div class="LoadTraffic">
          <div
            id="myChart8"
            style="width: 400px; height: 260px; float: left; zoom: 1"
          />
        </div>
      </div> -->

      <!-- <div class="topoPanel">
        <svg
          class="topoSvg"
          viewBox="0 0 940 580"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            <linearGradient
              id="cloudStroke"
              x1="0%"
              y1="0%"
              x2="100%"
              y2="100%"
            >
              <stop offset="0%" stop-color="rgba(146,220,255,0.9)" />
              <stop offset="100%" stop-color="rgba(86,165,255,0.4)" />
            </linearGradient>
            <radialGradient id="cloudFill" cx="50%" cy="45%" r="72%">
              <stop offset="0%" stop-color="rgba(56,127,228,0.30)" />
              <stop offset="100%" stop-color="rgba(12,42,101,0.12)" />
            </radialGradient>
            <radialGradient id="nodeDot" cx="50%" cy="45%" r="65%">
              <stop offset="0%" stop-color="#8dffff" />
              <stop offset="65%" stop-color="#55d4ff" />
              <stop offset="100%" stop-color="#227fe0" />
            </radialGradient>
            <linearGradient id="linkLine" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stop-color="rgba(162,226,255,0.12)" />
              <stop offset="50%" stop-color="rgba(169,230,255,0.92)" />
              <stop offset="100%" stop-color="rgba(162,226,255,0.12)" />
            </linearGradient>
            <filter id="glowSoft">
              <feGaussianBlur stdDeviation="2.8" result="blur" />
              <feMerge>
                <feMergeNode in="blur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
            </filter>
            <filter id="glowCloudInnerCyan" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur in="SourceGraphic" stdDeviation="2.8" result="outerBlur" />
              <feMerge result="outerMerged">
                <feMergeNode in="outerBlur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
              <feGaussianBlur in="SourceAlpha" stdDeviation="1.8" result="innerBlur" />
              <feComposite in="innerBlur" in2="SourceAlpha" operator="in" result="innerMask" />
              <feColorMatrix
                in="innerMask"
                type="matrix"
                values="0 0 0 0 0.42 0 0 0 0 0.86 0 0 0 0 1 0 0 0 0.7 0"
                result="innerGlow"
              />
              <feComposite in="innerGlow" in2="SourceGraphic" operator="atop" result="innerApplied" />
              <feMerge>
                <feMergeNode in="outerMerged" />
                <feMergeNode in="innerApplied" />
              </feMerge>
            </filter>
            <filter id="glowCloudInnerBlue" x="-20%" y="-20%" width="140%" height="140%">
              <feGaussianBlur in="SourceGraphic" stdDeviation="2.8" result="outerBlur" />
              <feMerge result="outerMerged">
                <feMergeNode in="outerBlur" />
                <feMergeNode in="SourceGraphic" />
              </feMerge>
              <feGaussianBlur in="SourceAlpha" stdDeviation="1.8" result="innerBlur" />
              <feComposite in="innerBlur" in2="SourceAlpha" operator="in" result="innerMask" />
              <feColorMatrix
                in="innerMask"
                type="matrix"
                values="0 0 0 0 0.32 0 0 0 0 0.58 0 0 0 0 0.98 0 0 0 0.72 0"
                result="innerGlow"
              />
              <feComposite in="innerGlow" in2="SourceGraphic" operator="atop" result="innerApplied" />
              <feMerge>
                <feMergeNode in="outerMerged" />
                <feMergeNode in="innerApplied" />
              </feMerge>
            </filter>
            <path
              id="topoCloudProto"
              d="M5050 6750 c-442 -39 -856 -157 -1248 -356 -418 -214 -819 -541
-1088 -888 l-59 -77 -55 6 c-30 3 -89 10 -130 15 -102 12 -350 12 -468 -1
-259 -28 -506 -99 -739 -213 -922 -452 -1419 -1464 -1217 -2476 171 -851 824
-1534 1666 -1740 195 -48 352 -63 583 -57 206 5 297 17 483 63 l103 25 102
-97 c556 -530 1186 -832 1942 -931 163 -21 580 -24 740 -5 388 46 725 140
1056 293 l85 40 80 -36 c703 -324 1486 -400 2216 -215 730 185 1365 601 1837
1202 l53 68 69 0 c158 0 396 52 584 127 759 304 1231 1088 1145 1902 -77 724
-556 1325 -1248 1562 -88 30 -255 69 -295 69 -19 0 -35 19 -87 106 -119 201
-289 421 -465 603 -466 482 -1075 818 -1721 950 -709 145 -1392 67 -2070 -235
l-102 -46 -51 27 c-74 37 -260 112 -376 152 -201 68 -459 125 -695 153 -128
15 -500 21 -630 10z"
            />
          </defs>

          <g transform="translate(250 10) scale(0.032)">
            <use href="#topoCloudProto" class="topoCloudShapeMain" vector-effect="non-scaling-stroke" />
          </g>
          <g transform="translate(-24 170) scale(0.032)">
            <use href="#topoCloudProto" class="topoCloudShapeSub" vector-effect="non-scaling-stroke" />
          </g>
          <g transform="translate(406 170) scale(0.032)">
            <use href="#topoCloudProto" class="topoCloudShapeSub" vector-effect="non-scaling-stroke" />
          </g>

          <line class="topoSvgLink" x1="348" y1="186" x2="292" y2="260" />
          <line class="topoSvgLink" x1="542" y1="186" x2="626" y2="258" />
          <line class="topoSvgLink" x1="322" y1="216" x2="432" y2="214" />
          <line class="topoSvgLink" x1="458" y1="214" x2="596" y2="214" />
          <line class="topoSvgLink" x1="214" y1="332" x2="286" y2="332" />
          <line class="topoSvgLink" x1="628" y1="332" x2="706" y2="332" />
          <line class="topoSvgLink" x1="216" y1="360" x2="164" y2="458" />
          <line class="topoSvgLink" x1="660" y1="360" x2="742" y2="458" />

          <text class="topoNodeText" x="440" y="72">CR16K-126</text>
          <ellipse class="topoNodeDot" cx="438" cy="94" rx="20" ry="13" />
          <text class="topoNodeText" x="334" y="136">CR16K-136</text>
          <ellipse class="topoNodeDot" cx="338" cy="158" rx="18" ry="12" />
          <text class="topoNodeText" x="520" y="136">CR16K-137</text>
          <ellipse class="topoNodeDot" cx="532" cy="158" rx="18" ry="12" />

          <text class="topoCloudTextMain" x="468" y="220">确定性骨干网</text>

          <text class="topoNodeText" x="118" y="306">CE_2_87_p2</text>
          <ellipse class="topoNodeDot" cx="132" cy="328" rx="18" ry="12" />
          <text class="topoNodeText" x="94" y="384">CE_2_91_p2</text>
          <ellipse class="topoNodeDot" cx="112" cy="406" rx="18" ry="12" />
          <text class="topoNodeText" x="232" y="384">CE_2_92_p2</text>
          <ellipse class="topoNodeDot" cx="252" cy="406" rx="18" ry="12" />
          <text class="topoCloudTextEdge" x="188" y="436">北扩TSN</text>
          <text class="topoCloudTextEdge" x="188" y="472">边缘网</text>

          <text class="topoNodeText" x="620" y="306">CE_1_88_p1</text>
          <ellipse class="topoNodeDot" cx="700" cy="328" rx="18" ry="12" />
          <text class="topoNodeText" x="566" y="384">CE_1_90_p1</text>
          <ellipse class="topoNodeDot" cx="614" cy="406" rx="18" ry="12" />
          <text class="topoNodeText" x="720" y="384">CE_1_89_p1</text>
          <ellipse class="topoNodeDot" cx="750" cy="406" rx="18" ry="12" />
          <text class="topoCloudTextEdge" x="672" y="436">南扩TSN</text>
          <text class="topoCloudTextEdge" x="672" y="472">边缘网</text>

          <rect
            class="topoTerminalDot"
            x="226"
            y="500"
            width="30"
            height="30"
            rx="6"
          />
          <rect
            class="topoTerminalDot"
            x="774"
            y="500"
            width="30"
            height="30"
            rx="6"
          />
          <text class="topoTerminalText" x="242" y="568">TESTER_01</text>
          <text class="topoTerminalText" x="788" y="568">CAMERA_01</text>
        </svg>
      </div> -->

      <img src="~@/assets/situation2/module_title.png" class="title7" />
      <p class="NwarningTitle">调度记录</p>
      <div class="background7">
        <div class="businessList">
          <p v-if="dispatchLoading" class="businessEmptyTip">调度记录加载中...</p>
          <p v-else-if="dispatchError" class="businessEmptyTip error">调度记录加载失败</p>
          <p
            v-else-if="!businessMockList || businessMockList.length === 0"
            class="businessEmptyTip"
          >
            暂无调度记录
          </p>
          <div
            v-for="item in businessMockList"
            :key="item.id"
            class="businessCard"
          >
            <!-- <div class="businessLeft">
              <span class="businessDot" />
              <p class="businessName">调度记录</p>
            </div> -->
            <div class="businessMiddle">
              <p>
                <span>源节点:</span>{{ item.sourcenode || "" }}
                <span class="inlineGap">目的节点:</span>{{ item.destinationnode || "" }}
              </p>
              <p><span>计算节点:</span>{{ item.computenode || "" }}</p>
              <p><span>迁移路径:</span>{{ item.route || "" }}</p>
              <p><span>策略:</span>{{ item.strategy || "" }}</p>
              <p><span>优化值:</span>{{ item.relativeOptimizationParam || "" }}</p>
              <p><span>时间:</span>{{ item.timestampText || "" }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </scale-box>
</template>

<script>
import ScaleBox from "@/components/ScaleBox/index";
import axios from "axios";
import {
  getDeploymentList,
  getNode,
  getNodeRes,
  getCloudNode,
  getPod,
  getMessageNum,
  getWarnMessage,
  getNetworkTopology,
} from "@/api/dashboard";
import { getNodePage } from "@/api/deviceManage";
export default {
  name: "Situation",
  components: { ScaleBox },
  data() {
    return {
      myChart: "",
      opinion: ["PodScheduled", "Ready", "NotReady", "Initialized"],
      opinionData: [{ value: 0 }, { value: 0 }, { value: 0 }, { value: 0 }],
      tableData: [],
      month: "",
      year: "",
      day: "",
      hour: "",
      mint: "",
      week: "",
      animate: false,
      items: [
        { name: "0" },
        { name: "1" },
        { name: "2" },
        { name: "3" },
        { name: "4" },
        { name: "5" },
        { name: "6" },
        { name: "7" },
        { name: "8" },
        { name: "9" },
      ],
      // api
      MarginDeploymentNum: "",
      CoreCloudDay: "",
      CloudNodeNum: 0,
      EdgeNodeNum: 0,
      PodNum: null,
      Pods: [],
      MesNum: "", // 报文数量
      linkFlowMockList: [
        { name: "CE_1_89_p1 -> CE_1_90_p1", speed: "2.41", percent: 96 },
        { name: "CE_1_90_p1 -> CE_1_88_p1", speed: "2.41", percent: 95 },
        { name: "CR16K-137 -> CR16K-125", speed: "2.29", percent: 91 },
        { name: "CR16K-126 -> CR16K-136", speed: "2.14", percent: 86 },
        { name: "CE_2_87_p2 -> CE_2_92_p2", speed: "2.08", percent: 82 },
      ],
      resourceMockNodes: [
        "CE_1_90_p1",
        "CE_2_87_p2",
        "CE_1_89_p1",
        "CE_2_91_p2",
      ],
      resourceMockCpu: [6, 3, 4, 2],
      resourceMockMemory: [60, 56, 55, 54],
      deviceListMock: [],
      businessMockList: [],
      dispatchLoading: false,
      dispatchError: false,
      routerLinkLines: [],
      trafficTimeMock: [
        "17:17:12",
        "17:19:02",
        "17:20:52",
        "17:22:42",
        "17:24:32",
        "17:26:22",
      ],
      trafficTopMock: [2, 2, 2, 2, 2, 2],
      trafficBottomMock: [0.5, 0.5, 0.5, 0.5, 0.5, 0.5],
      latencyTimeMock: [
        "17:17:12",
        "17:19:02",
        "17:20:52",
        "17:22:42",
        "17:24:32",
        "17:26:22",
      ],
      latencyTopMock: [33, 35, 34, 33, 34, 35],
      latencyBottomMock: [27, 27, 27, 27, 27, 27],
      chart3Data: [
        { value: 0, name: "正常" },
        // { value: 0, name: '预警' },
        { value: 0, name: "离线" },
        { value: 0, name: "其他" },
      ],
      chart4Data: [
        { value: 0, name: "正常" },
        // { value: 0, name: '预警' },
        { value: 0, name: "离线" },
        { value: 0, name: "其他" },
      ],
      LoadStatus: [{ value: 10 }],
      memoryList: [0, 0],
      CPUList: [0, 0],
      hover: false,
      hover2: false,
      hover3: false,
      hover4: false,
      hover5: false,
      hover6: false,
      hover7: false,
      hover8: false,
      hover9: false,
      hover10: false,
      hover11: false,
      hover12: false,
      hover13: false,
      hover14: false,
      routerLinkTimer: null,
    };
  },
  created() {},
  mounted: function () {
    console.log("[situation] mounted entered");
    this.getDispatchRecords();
    this.getRouterTopologyLinks();
    this.getCurrentTime();
    this.created();
    this.getMarginDeployment();
    this.getCoreCloudDay();
    this.refreshNodeCountsByApi();
    this.getNodeHealth();
    this.getDeploymentHealth();
    this.getPods();
    this.drawLatencyMockChart();
    this.drawResourceMockChart();
    this.timer1 = setInterval(this.scroll, 1000);
    // 新加的
    this.getPodNum();
    this.getMesNum();
    this.getWarnMes();
    this.drawTrafficMockChart();
    this.routerLinkTimer = setInterval(() => {
      this.getRouterTopologyLinks();
    }, 5000);
  },
  methods: {
    getRouterTopologyLinks() {
      console.log("[situation] getRouterTopologyLinks entered");
      const routerNames = ["dep-center", "dep-edge1", "dep-edge2"];
      const linePos = {
        "dep-center": { x: 280, y: 42 },
        "dep-edge1": { x: 112, y: 222 },
        "dep-edge2": { x: 448, y: 222 },
      };
      const validPairs = new Set([
        "dep-center|dep-edge1",
        "dep-edge1|dep-center",
        "dep-center|dep-edge2",
        "dep-edge2|dep-center",
        "dep-edge1|dep-edge2",
        "dep-edge2|dep-edge1",
      ]);

      getNetworkTopology({})
        .then((res) => {
          console.log("[situation] router topology raw response:", res);
          const payload = res && res.topo ? res.topo : res || {};
          const nodes = Array.isArray(payload.nodes) ? payload.nodes : [];
          const links = Array.isArray(payload.links) ? payload.links : [];
          console.log(
            "[situation] router topology payload summary:",
            {
              hasTopo: !!(res && res.topo),
              nodesLength: nodes.length,
              linksLength: links.length,
              payloadKeys: Object.keys(payload || {}),
            }
          );
          const idToName = {};
          nodes.forEach((n) => {
            if (n && n.id !== undefined) {
              idToName[n.id] = n.name || "";
            }
          });
          const routerNodeMap = nodes
            .filter((n) => n && routerNames.includes(n.name))
            .map((n) => ({ id: n.id, name: n.name }));
          console.log("[situation] router nodes found in topology:", routerNodeMap);

          const linkLines = [];
          const matchedLinks = [];
          links.forEach((link, idx) => {
            if (!link) return;
            const sourceName = idToName[link.srcId] || link.source || "";
            const targetName = idToName[link.dstId] || link.target || "";
            if (!sourceName || !targetName) return;
            if (!validPairs.has(`${sourceName}|${targetName}`)) return;
            const from = linePos[sourceName];
            const to = linePos[targetName];
            if (!from || !to) return;
            matchedLinks.push({
              idx,
              srcId: link.srcId,
              dstId: link.dstId,
              sourceName,
              targetName,
            });
            linkLines.push({
              id: `${sourceName}-${targetName}-${idx}`,
              x1: from.x,
              y1: from.y,
              x2: to.x,
              y2: to.y,
              mx: (from.x + to.x) / 2,
              my: (from.y + to.y) / 2 - 6,
              delayText:
                link.delay !== undefined && link.delay !== null
                  ? `${Number(link.delay).toFixed(2)} ms`
                  : "-- ms",
            });
          });

          this.routerLinkLines = linkLines;
          console.log("[situation] router matched links:", matchedLinks);
          console.log("[situation] routerLinkLines result:", this.routerLinkLines);
        })
        .catch((err) => {
          console.error("[situation] 获取路由器拓扑连线失败:", err);
          this.routerLinkLines = [];
        });
    },
    getDispatchRecords() {
      console.log("[situation] getDispatchRecords entered");
      this.dispatchLoading = true;
      this.dispatchError = false;
      console.log("[situation] request /deploy/list start");
      axios
        .get("/deploy/list")
        .then((res) => {
          console.log("[situation] request /deploy/list success");
          const payload = res.data ? res.data : [];
          console.log("[situation] /deploy/list payload:", payload);
          let list = payload;
          if (
            payload &&
            !Array.isArray(payload) &&
            Array.isArray(payload.data)
          ) {
            list = payload.data;
          }
          if (
            payload &&
            !Array.isArray(payload) &&
            Array.isArray(payload.list)
          ) {
            list = payload.list;
          }
          if (
            payload &&
            !Array.isArray(payload) &&
            payload.data &&
            !Array.isArray(payload.data) &&
            Array.isArray(payload.data.list)
          ) {
            list = payload.data.list;
          }
          if (
            payload &&
            !Array.isArray(payload) &&
            payload.result &&
            !Array.isArray(payload.result) &&
            Array.isArray(payload.result.list)
          ) {
            list = payload.result.list;
          }
          if (!Array.isArray(list)) list = [];
          console.log("[situation] /deploy/list list length:", list.length);

          const normalized = list.map((item, idx) => {
            const obj = item || {};
            const rawTimestamp = obj.timestamp;
            let timestampText = obj.timestampText || "";
            if (
              !timestampText &&
              rawTimestamp !== undefined &&
              rawTimestamp !== null &&
              rawTimestamp !== ""
            ) {
              const numericTs = Number(rawTimestamp);
              if (!Number.isNaN(numericTs)) {
                const ms = numericTs < 1e12 ? numericTs * 1000 : numericTs;
                const dt = new Date(ms);
                if (!Number.isNaN(dt.getTime())) {
                  const pad = (n) => String(n).padStart(2, "0");
                  timestampText = `${dt.getFullYear()}-${pad(
                    dt.getMonth() + 1
                  )}-${pad(dt.getDate())} ${pad(dt.getHours())}:${pad(
                    dt.getMinutes()
                  )}:${pad(dt.getSeconds())}`;
                }
              }
            }

            let displayParam = obj.relativeOptimizationParam ?? "";
            const strategy = obj.strategy || "";
            if (displayParam !== "" && !isNaN(Number(displayParam))) {
              const val = Number(displayParam);
              if (strategy === "算力优先") {
                const pct = Math.abs((val - 1.0) * 100).toFixed(1);
                displayParam = `算力相对集群平均提升了${pct}%`;
              } else if (strategy) {
                const pct = Math.abs((1.0 - val) * 100).toFixed(1);
                const label = strategy.substring(0, 2);
                displayParam = `${label}相对集群平均降低了${pct}%`;
              } else {
                const pct = Math.abs((1.0 - val) * 100).toFixed(1);
                displayParam = `指标相对优化${pct}%`;
              }
            }

            return {
              ...obj,
              id: obj.id ?? obj.timestamp ?? idx,
              sourcenode: obj.sourcenode ?? obj.sourceNode ?? "",
              destinationnode:
                obj.destinationnode ?? obj.destinationNode ?? "",
              computenode: obj.computenode ?? obj.nodeName ?? "",
              route: obj.route ?? obj.transmissionPath ?? "",
              strategy: obj.strategy ?? "",
              relativeOptimizationParam: displayParam,
              timestampText,
            };
          });
          console.log(
            "[situation] dispatch normalized length:",
            normalized.length
          );

          const sorted = normalized
            .slice()
            .sort((a, b) => (b.timestamp || 0) - (a.timestamp || 0));
          const filtered = sorted.filter((x) => x.route !== "无需迁移");
          this.businessMockList = filtered.length
            ? filtered.slice(0, 4)
            : sorted.slice(0, 4);
          localStorage.setItem(
            "migratecard",
            JSON.stringify(this.businessMockList)
          );
          console.log("[situation] dispatch fallback used:", !filtered.length);
          console.log(
            "[situation] dispatch filtered/render length:",
            this.businessMockList.length
          );
          this.dispatchLoading = false;
        })
        .catch((err) => {
          console.error("deploy/list 获取调度记录失败：", err);
          const cached = JSON.parse(localStorage.getItem("migratecard")) || [];
          this.businessMockList = Array.isArray(cached) ? cached.slice(0, 5) : [];
          this.dispatchError = this.businessMockList.length === 0;
          console.log(
            "[situation] dispatch cached length:",
            this.businessMockList.length
          );
          this.dispatchLoading = false;
        });
    },
    /**
     * @description: 缩放容器变化
     * @param {*} val
     * @return {*}
     */
    scaleChange(val) {
      this.$refs.providerTopo.scaleChangeHandle();
    },
    drawResourceMockChart() {
      const chartDom = document.getElementById("myChart2");
      if (!chartDom) {
        console.warn("[situation] #myChart2 not found, skip drawResourceMockChart");
        return;
      }
      const myChart2 = this.$echarts.init(chartDom);
      window.addEventListener("resize", function () {
        myChart2.resize();
      });
      myChart2.setOption({
        grid: {
          top: 28,
          left: 36,
          right: 22,
          bottom: 42,
        },
        legend: {
          right: 18,
          top: 20,
          itemWidth: 10,
          itemHeight: 6,
          textStyle: {
            color: "rgba(210, 230, 255, 0.9)",
            fontSize: 12,
          },
          data: ["CPU", "内存"],
        },
        xAxis: {
          type: "category",
          data: this.resourceMockNodes,
          axisTick: { show: false },
          axisLine: {
            lineStyle: { color: "rgba(131, 185, 236, 0.35)" },
          },
          axisLabel: {
            color: "rgba(186, 214, 245, 0.85)",
            fontSize: 12,
            interval: 0,
          },
        },
        yAxis: {
          type: "value",
          min: 0,
          max: 70,
          interval: 10,
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: {
            color: "rgba(182, 209, 236, 0.75)",
            fontSize: 12,
          },
          splitLine: {
            lineStyle: { color: "rgba(120, 173, 226, 0.18)" },
          },
        },
        series: [
          {
            name: "CPU",
            type: "bar",
            data: this.resourceMockCpu,
            barWidth: 8,
            barGap: "50%",
            itemStyle: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: "rgba(31, 86, 216, 0.95)" },
                { offset: 1, color: "rgba(31, 86, 216, 0.25)" },
              ]),
            },
          },
          {
            name: "内存",
            type: "bar",
            data: this.resourceMockMemory,
            barWidth: 8,
            itemStyle: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: "rgba(50, 216, 255, 0.95)" },
                { offset: 1, color: "rgba(50, 216, 255, 0.25)" },
              ]),
            },
          },
        ],
      });
    },
    // 接口
    getPodNum() {
      getPod().then((res) => {
        this.PodNum = res.length;
      });
    },
    refreshNodeCountsByApi() {
      getNodePage({ page: 1, number: 50 }).then((res) => {
        let edgeCount = 0;
        let masterCount = 0;
        const nodes = Array.isArray(res) ? res : [];

        nodes.forEach((node) => {
          if (node.category === "cloud") masterCount++;
          if (node.category === "edge") edgeCount++;
        });

        this.EdgeNodeNum = edgeCount;
        this.CloudNodeNum = masterCount;
        this.deviceListMock = nodes.map((node, idx) => ({
          id: node.id ?? idx,
          name: node.name ?? "",
          category: node.category ?? "",
          status: node.status ?? "",
          ip: node.ip ?? "",
          creationTimestamp: node.creationTimestamp ?? "",
        }));
      });
    },
    getMesNum() {
      getMessageNum().then((res) => {
        //console.log('报文数量', res)
        this.MesNum = res.value[1];
      });
    },
    getWarnMes() {
      getWarnMessage().then((res) => {
        for (let i = 0; i < res.length; i++) {
          this.tableData[i] = {
            num: res[i].labels.NodeName,
            warn: res[i].labels.alertname,
            sate: res[i].state,
          };
        }
        this.tableData = JSON.parse(JSON.stringify(this.tableData));
        console.log("告警信息", res); //this.tableData
      });
    },
    getLoadStatus() {
      // 负载情况
      getNodeRes().then((res) => {
        this.LoadStatus[0].value = parseInt(
          ((res.cpuPercent + res.memoryPercent) / 2) * 100
        );
        this.$nextTick(() => {
          this.drawLine5();
        });
      });
    },
    getResLeft() {
      // 资源余量
      getNodeRes().then((res) => {
        this.CPUList[0] = res.memoryCapacity - res.memoryUsage;
        this.CPUList[1] = res.cpuCapacity - res.cpuUsage;
        this.memoryList[0] = res.memoryUsage;
        this.memoryList[1] = res.cpuUsage;
        this.$nextTick(() => {
          this.drawLine2();
        });
      });
    },
    getMarginDeployment() {
      getNode().then((res) => {
        this.MarginDeploymentNum = res.length;
      });
    },
    getCoreCloudDay() {
      getCloudNode().then((res) => {
        this.CoreCloudDay = res[0].runningTime.slice(0, 2);
      });
    },
    getNodeHealth() {
      getNode().then((res) => {
        //console.log('节点健康', res)
        for (let i = 0; i < res.length; i++) {
          if (res[i].status === "Ready") {
            this.chart3Data[0].value++;
          }
        }
        this.$nextTick(() => {
          this.drawLine3();
        });
      });
    },
    getDeploymentHealth() {
      getDeploymentList().then((res) => {
        // console.log('应用健康', res)
        for (let i = 0; i < res.length; i++) {
          if (res[i].replicasStatus === "Ready") {
            this.chart4Data[0].value++;
          }
        }
        this.$nextTick(() => {
          this.drawLine4();
        });
      });
    },
    getPods() {
      getPod().then((res) => {
        for (let i = 0; i < res.length; i++) {
          if (res[i].status === "PodScheduled") {
            this.opinionData[0].value++;
          }
          if (res[i].status === "Ready") {
            this.opinionData[1].value++;
          }
          if (res[i].status === "ContainersNotReady") {
            this.opinionData[2].value++;
          }
          if (res[i].status === "Initialized") {
            this.opinionData[3].value++;
          }
        }
        this.$nextTick(() => {
          this.drawLine();
        });
      });
    },

    // others
    scroll() {
      const con1 = this.$refs.con1;
      if (!con1) {
        return;
      }
      con1.style.marginTop = "-60px"; // 设置style样式 向上移动30px
      this.animate = !this.animate;
      var that = this; // 在异步函数中会出现this的偏移问题，此处一定要先保存好this的指向
      setTimeout(function () {
        that.items.push(that.items[0]); // 尾部追加数组的第一个，放到数组最后
        that.items.shift(); // 删除第一个元素
        con1.style.marginTop = "0px"; // 设置style样式 向上移动30px 再回到原位
        that.animate = !that.animate; // 这个地方如果不把animate 取反会出现消息回滚的现象，此时把ul 元素的过渡属性取消掉就可以完美实现无缝滚动的效果了
      }, 500);
    },
    System() {
      this.$router.push("/dashboard");
      // clearInterval(this.timer1)
      this.destroyed();
    },
    tableRowClassName({ row, rowIndex }) {
      if (rowIndex % 2 === 0) {
        return "success-row";
      }
      return "nor";
    },
    getCurrentTime() {
      // 获取当前时间并打印
      // var _this = this
      this.year = new Date().getFullYear();
      this.month = new Date().getMonth() + 1;
      this.day = new Date().getDate();
      const wk = new Date().getDay();
      this.hour = new Date().getHours();
      this.mint =
        new Date().getMinutes() < 10
          ? "0" + new Date().getMinutes()
          : new Date().getMinutes();
      const weeks = [
        "星期日",
        "星期一",
        "星期二",
        "星期三",
        "星期四",
        "星期五",
        "星期六",
      ];
      this.week = weeks[wk];
      // console.log('第一次的时间', this.year, this.month, this.day, this.hour, this.mint, this.week)
    },
    created() {
      this.ReckonTime();
    },
    destroyed() {
      clearInterval(this.Polling);
      clearInterval(this.routerLinkTimer);
      console.log("停止改变时间");
    },
    ReckonTime() {
      this.Polling = setInterval(() => {
        this.year = new Date().getFullYear();
        this.month = new Date().getMonth() + 1;
        this.day = new Date().getDate();
        this.hour = new Date().getHours();
        const wk = new Date().getDay();
        this.mint =
          new Date().getMinutes() < 10
            ? "0" + new Date().getMinutes()
            : new Date().getMinutes();
        const weeks = [
          "星期日",
          "星期一",
          "星期二",
          "星期三",
          "星期四",
          "星期五",
          "星期六",
        ];
        this.week = weeks[wk];
        // console.log(this.year, this.month, this.day, this.hour, this.mint, this.week, '获取时间')
      }, 10000);
    },
    drawLine() {
      this.myChart = this.$echarts.init(document.getElementById("myChart"));
      this.myChart.setOption({
        tooltip: {
          trigger: "item",
          formatter: "{b} : {c}",
        },
        xAxis: {
          axisLabel: {
            interval: 0,
            show: true,
            textStyle: {
              color: "rgb(255, 255, 255)", // 这里是改变字体颜色
              fontSize: 15, // 字体大小
            },
          },
          offset: 2,
          axisLine: {
            show: true, // 是否显示X轴线
            lineStyle: {
              color: "rgb(252, 252, 252, 0.445)", // Y轴线颜色
              width: 1, // 线的大小
              // type: 'solid' // Y轴线的类型
            },
          },
          axisTick: {
            show: false, // 隐藏，不显示
          },
          data: this.opinion,
        },
        yAxis: {
          type: "value",
          name: "单位/条",
          nameTextStyle: {
            color: "white",
            padding: [0, -600, 0, 0],
          },
          max: 15,
          min: 0,
          interval: 3,
          axisLabel: {
            show: true,
            textStyle: {
              color: "rgb(255, 255, 255)", // 这里是改变字体颜色
              fontSize: 12, // 字体大小
            },
          },
          axisLine: {
            show: true, // 是否显示Y轴线
            lineStyle: {
              color: "rgb(252, 252, 252, 0.445)", // Y轴线颜色
              width: 1, // 线的大小
              // type: 'solid' // Y轴线的类型
            },
          },
          offset: -4,
          splitLine: {
            show: true,
            lineStyle: {
              type: "solid", // dashed
              color: "rgb(252, 252, 252, 0.445)",
            },
          },
          axisTick: {
            show: false, // 隐藏，不显示
          },
        },
        series: [
          {
            name: "评估概率",
            type: "bar",
            barGap: "0%",
            barCategoryGap: "0%",
            barWidth: "50%", // 柱形粗细
            data: this.opinionData,
            // datasetIndex: 1,
            label: {
              normal: {
                show: true,
                textStyle: {
                  color: "white",
                },
                position: "top",
              },
              formatter: "{@value}",
            },
            itemStyle: {
              // barBorderRadius: [3, 3, 0, 0],
              emphasis: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: "rgba(26, 230, 26, 0.5)",
              },
              color: function (params) {
                var colorList = [
                  "#d42727",
                  "#ffc64b",
                  "#b2bfe5",
                  "#EE9201",
                  "#29AAE3",
                  "#fd80a8",
                  "#0AAF9F",
                ];
                return colorList[params.dataIndex];
              },
            },
          },
        ],
      });
    },
    drawLine2() {
      // 基于准备好的dom，初始化echarts实例
      const myChart2 = this.$echarts.init(document.getElementById("myChart2"));
      // 监听屏幕变化自动缩放图表
      window.addEventListener("resize", function () {
        myChart2.resize();
      });
      // 绘制图表
      myChart2.setOption({
        color: ["#74d1fd", "#009ae4", "#0071c1"],
        // 设置图表的位置
        grid: {
          x: 40, // 左间距
          y: 60, // 上间距
          x2: 50, // 右间距
          y2: 30, // 下间距
          containLabel: true, // grid 区域是否包含坐标轴的刻度标签, 常用于『防止标签溢出』的场景
        },
        // 提示框组件
        tooltip: {
          trigger: "axis", // 触发类型, axis: 坐标轴触发
          axisPointer: {
            // 指示器类型  'line' 直线指示器 'shadow' 阴影指示器 'none' 无指示器 'cross' 十字准星指示器。
            // 其实是种简写，表示启用两个正交的轴的 axisPointer。
            type: "none",
          },
          textStyle: {
            color: "#cdd3ee", // 文字颜色
          },
          // 提示框浮层内容格式器，支持字符串模板和回调函数两种形式
          // 折线（区域）图、柱状（条形）图、K线图 : {a}（系列名称），{b}（类目值），{c}（数值）, {d}（无）
          formatter: "{b}<br />{a0}: {c0}<br />{a1}: {c1}",
        },
        // 图例组件
        legend: {
          textStyle: {
            // 文本样式
            fontSize: 12,
            color: "white",
          },
          right: 50, // 定位
          top: 20,
          data: ["已占用", "未使用"], // 图例的数据数组
        },
        // X轴
        xAxis: {
          type: "value", // 坐标轴类型,   'value' 数值轴，适用于连续数据
          // 坐标轴刻度
          axisTick: {
            show: false, // 是否显示坐标轴刻度 默认显示
          },
          // 坐标轴轴线
          axisLine: {
            // 是否显示坐标轴轴线 默认显示
            show: true, // 是否显示坐标轴轴线 默认显示
            lineStyle: {
              color: "rgb(252, 252, 252, 0.445)", // Y轴线颜色
              width: 1, // 线的大小
              // type: 'solid' // Y轴线的类型
            },
          },
          // 坐标轴在图表区域中的分隔线
          splitLine: {
            show: true, // 是否显示分隔线。默认数值轴显示
            lineStyle: {
              color: "rgb(252, 252, 252, 0.445)", // Y轴线颜色
              width: 1, // 线的大小
              // type: 'solid' // Y轴线的类型
            },
          },
          // 坐标轴刻度标签
          axisLabel: {
            show: false, // 是否显示刻度标签 默认显示
            textStyle: {
              color: "rgb(255, 255, 255)", // 这里是改变字体颜色
              fontSize: 15, // 字体大小
            },
          },
        },
        yAxis: [
          // 左侧Y轴
          {
            type: "category", // 坐标轴类型,  'category' 类目轴，适用于离散的类目数据，为该类型时必须通过 data 设置类目数据
            name: "单位/万",
            nameTextStyle: {
              color: "white",
              padding: [0, -60, 0, 0],
            },
            // 坐标轴刻度
            axisTick: {
              show: false, // 是否显示坐标轴刻度 默认显示
            },
            // 坐标轴轴线
            axisLine: {
              // 是否显示坐标轴轴线 默认显示
              show: false, // 是否显示坐标轴轴线 默认显示
            },
            // 坐标轴在图表区域中的分隔线
            splitLine: {
              show: false, // 是否显示分隔线。默认数值轴显示
            },
            // 坐标轴刻度标签
            axisLabel: {
              show: true, // 是否显示刻度标签 默认显示
              fontSize: 15, // 文字的字体大小
              color: "white", // 刻度标签文字的颜色
              // 使用字符串模板，模板变量为刻度默认标签 {value}
              formatter: "{value}",
            },
            data: ["存储", "算力"], // 类目数据，在类目轴（type: 'category'）中有效
          },
          // 右侧Y轴
          {
            type: "category", // 坐标轴类型
            // 坐标轴轴线
            axisLine: {
              show: true,
              lineStyle: {
                color: "rgb(252, 252, 252, 0.15)", // Y轴线颜色
                width: 1, // 线的大小
                // type: 'solid' // Y轴线的类型
              },
            },
            // 坐标轴刻度
            axisTick: {
              show: false,
            },
            // 坐标轴刻度标签
            axisLabel: {
              show: true, // 是否显示刻度标签 默认显示
              fontSize: 15, // 文字的字体大小
              color: "white", // 刻度标签文字的颜色
              // 使用字符串模板，模板变量为刻度默认标签 {value}
              formatter: "{value}",
            },
            // data: ['ZB', 'PFLOPS']
            data: ["MB", "m"],
          },
        ],
        // 系列列表
        series: [
          {
            type: "bar", // 系列类型
            name: "已占用", // 系列名称, 用于tooltip的显示, legend 的图例筛选
            // 数据堆叠，同个类目轴上系列配置相同的stack值后，后一个系列的值会在前一个系列的值上相加
            stack: "总量",
            barMaxWidth: 26, // 柱条的最大宽度，不设时自适应
            // 图形上的文本标签
            label: {
              show: true,
              // 标签的位置 left right bottom top inside，绝对的像素值 position: [10, 10]，相对的百分比 position: ['50%', '50%']
              position: "inside",
            },
            data: this.memoryList, // 系列中的数据内容数组
          },
          {
            type: "bar", // 系列类型
            name: "未使用", // 系列名称, 用于tooltip的显示, legend 的图例筛选
            // 数据堆叠，同个类目轴上系列配置相同的stack值后，后一个系列的值会在前一个系列的值上相加
            stack: "总量",
            barMaxWidth: 26, // 柱条的最大宽度，不设时自适应
            // 图形上的文本标签
            label: {
              show: true,
              // 标签的位置 left right bottom top inside，绝对的像素值 position: [10, 10]，相对的百分比 position: ['50%', '50%']
              position: "inside",
            },
            data: this.CPUList, // 系列中的数据内容数组
          },
        ],
      });
    },
    drawLine3() {
      const myChart3 = this.$echarts.init(document.getElementById("myChart3"));
      // 监听屏幕变化自动缩放图表
      window.addEventListener("resize", function () {
        myChart3.resize();
      });
      // 绘制图表
      myChart3.setOption({
        // grid: { containLabel: true },
        tooltip: {
          trigger: "item",
          formatter: "{a} <br/>{b} : {d}%",
        },
        // color: ['#57befa', 'rgb(255, 107, 144)', 'rgb(250, 177, 82)', 'rgb(108, 147, 253)'],
        series: [
          {
            name: "节点健康",
            type: "pie",
            radius: ["47%", "77%"],
            // avoidLabelOverlap: false,
            center: ["47%", "52%"],
            label: {
              show: true,
              textStyle: {
                color: "white",
                fontSize: 15,
              },
              formatter(param) {
                // correct the percentage
                return param.name + " (" + param.percent + "%)";
              },
            },
            itemStyle: {
              normal: {
                color: function (colors) {
                  var colorList = ["#009AE4", "#fc8251", "#ef6567", "#91cd77"];
                  return colorList[colors.dataIndex];
                },
              },
            },
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: "rgba(0, 0, 0, 0.5)",
              },
            },
            data: this.chart3Data,
          },
        ],
      });
    },
    drawLine4() {
      const myChart4 = this.$echarts.init(document.getElementById("myChart4"));
      // 监听屏幕变化自动缩放图表
      window.addEventListener("resize", function () {
        myChart4.resize();
      });
      // 绘制图表
      myChart4.setOption({
        tooltip: {
          trigger: "item",
          formatter: "{a} <br/>{b} : {d}%",
        },
        series: [
          {
            name: "应用健康",
            type: "pie",
            radius: ["50%", "80%"],
            center: ["43%", "50%"],
            data: this.chart4Data,
            label: {
              show: true,
              textStyle: {
                color: "white",
                fontSize: 15,
              },
              formatter(param) {
                // correct the percentage
                return param.name + " (" + param.percent + "%)";
              },
            },
            itemStyle: {
              normal: {
                color: function (colors) {
                  var colorList = ["#009AE4", "#fc8251", "#ef6567", "#91cd77"];
                  return colorList[colors.dataIndex];
                },
              },
            },
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: "rgba(0, 0, 0, 0.5)",
              },
            },
          },
        ],
      });
    },
    drawLine5() {
      const myChart5 = this.$echarts.init(document.getElementById("myChart5"));
      // 监听屏幕变化自动缩放图表
      window.addEventListener("resize", function () {
        myChart5.resize();
      });
      // 绘制图表
      myChart5.setOption({
        series: [
          {
            startAngle: 200, // 仪表盘起始角度,默认 225。圆心 正右手侧为0度，正上方为90度，正左手侧为180度。
            endAngle: -20, // 仪表盘结束角度,默认 -45
            splitNumber: 8, // 分隔段数
            radius: "100%",
            center: ["50%", "55%"],
            type: "gauge",
            axisLine: {
              lineStyle: {
                width: 30,
                color: [
                  [0.25, "#57befa"],
                  [0.75, "rgb(250, 177, 82)"],
                  [1, "rgb(255, 107, 144)"],
                ],
              },
            },
            pointer: {
              itemStyle: {
                color: "inherit",
              },
            },
            axisTick: {
              distance: -30,
              length: 8,
              lineStyle: {
                color: "#fff",
                width: 2,
              },
            },
            splitLine: {
              distance: -30,
              length: 30,
              lineStyle: {
                color: "#fff",
                width: 4,
              },
            },
            axisLabel: {
              color: "inherit",
              distance: 40,
              fontSize: 15,
            },
            detail: {
              valueAnimation: true,
              formatter: "{value} %",
              fontSize: 20,
              offsetCenter: [0, "30%"], // 指示数字的位置
              color: "inherit",
            },
            data: this.LoadStatus,
          },
        ],
      });
    },
    drawTrafficMockChart() {
      const chartDom = document.getElementById("myChart8");
      if (!chartDom) {
        console.warn("[situation] #myChart8 not found, skip drawTrafficMockChart");
        return;
      }
      const myChart8 = this.$echarts.init(chartDom);
      window.addEventListener("resize", function () {
        myChart8.resize();
      });
      myChart8.setOption({
        grid: {
          top: 36,
          left: 66,
          right: 20,
          bottom: 32,
        },
        tooltip: {
          trigger: "axis",
          axisPointer: { type: "line" },
        },
        xAxis: {
          type: "category",
          boundaryGap: false,
          data: this.trafficTimeMock,
          axisTick: { show: false },
          axisLine: {
            lineStyle: { color: "rgba(124, 173, 223, 0.35)" },
          },
          axisLabel: {
            color: "rgba(190, 218, 245, 0.88)",
            fontSize: 12,
          },
        },
        yAxis: {
          type: "value",
          min: 0,
          max: 2.2,
          interval: 0.5,
          name: "Gbps",
          nameGap: 14,
          nameTextStyle: {
            color: "rgba(198, 227, 255, 0.92)",
            fontSize: 14,
            padding: [8, 0, 0, 0],
          },
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: {
            color: "rgba(180, 210, 238, 0.8)",
            fontSize: 12,
          },
          splitLine: {
            lineStyle: {
              color: "rgba(115, 165, 218, 0.18)",
            },
          },
        },
        series: [
          {
            type: "line",
            data: this.trafficTopMock,
            symbol: "circle",
            symbolSize: 8,
            smooth: false,
            lineStyle: { width: 3, color: "#4a9eff" },
            itemStyle: {
              color: "#61b2ff",
              borderColor: "#9fd1ff",
              borderWidth: 1,
            },
            areaStyle: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: "rgba(72, 149, 255, 0.32)" },
                { offset: 1, color: "rgba(72, 149, 255, 0.05)" },
              ]),
            },
          },
          {
            type: "line",
            data: this.trafficBottomMock,
            symbol: "circle",
            symbolSize: 8,
            smooth: false,
            lineStyle: { width: 3, color: "#37e3ff" },
            itemStyle: {
              color: "#49edff",
              borderColor: "#9bf7ff",
              borderWidth: 1,
            },
            areaStyle: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: "rgba(58, 234, 255, 0.22)" },
                { offset: 1, color: "rgba(58, 234, 255, 0.03)" },
              ]),
            },
          },
        ],
      });
    },
    drawLatencyMockChart() {
      const chartDom = document.getElementById("myChart6");
      if (!chartDom) {
        console.warn("[situation] #myChart6 not found, skip drawLatencyMockChart");
        return;
      }
      const myChart6 = this.$echarts.init(chartDom);
      window.addEventListener("resize", function () {
        myChart6.resize();
      });
      myChart6.setOption({
        grid: {
          top: 34,
          left: 52,
          right: 16,
          bottom: 32,
        },
        tooltip: {
          trigger: "axis",
          axisPointer: { type: "line" },
        },
        xAxis: {
          type: "category",
          boundaryGap: false,
          data: this.latencyTimeMock,
          axisTick: { show: false },
          axisLine: {
            lineStyle: { color: "rgba(124, 173, 223, 0.35)" },
          },
          axisLabel: {
            color: "rgba(190, 218, 245, 0.88)",
            fontSize: 12,
          },
        },
        yAxis: {
          type: "value",
          min: 0,
          max: 40,
          interval: 10,
          name: "ms",
          nameGap: 14,
          nameTextStyle: {
            color: "rgba(198, 227, 255, 0.92)",
            fontSize: 14,
            padding: [8, 0, 0, 0],
          },
          axisLine: { show: false },
          axisTick: { show: false },
          axisLabel: {
            color: "rgba(180, 210, 238, 0.8)",
            fontSize: 12,
          },
          splitLine: {
            lineStyle: {
              color: "rgba(115, 165, 218, 0.18)",
            },
          },
        },
        series: [
          {
            type: "line",
            data: this.latencyTopMock,
            symbol: "circle",
            symbolSize: 8,
            smooth: true,
            lineStyle: { width: 3, color: "#3e8eff" },
            itemStyle: {
              color: "#5ba8ff",
              borderColor: "#8ec7ff",
              borderWidth: 1,
            },
            areaStyle: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: "rgba(72, 149, 255, 0.28)" },
                { offset: 1, color: "rgba(72, 149, 255, 0.05)" },
              ]),
            },
          },
          {
            type: "line",
            data: this.latencyBottomMock,
            symbol: "circle",
            symbolSize: 8,
            smooth: false,
            lineStyle: { width: 3, color: "#37e3ff" },
            itemStyle: {
              color: "#49edff",
              borderColor: "#9bf7ff",
              borderWidth: 1,
            },
            areaStyle: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: "rgba(58, 234, 255, 0.22)" },
                { offset: 1, color: "rgba(58, 234, 255, 0.03)" },
              ]),
            },
          },
        ],
      });
    },
  },
};
</script>

<style lang="less" scoped>
.bigTitle {
  position: absolute;
  top: 0px;
  left: 310px;
  width: 1300px;
  height: 100px;
}
.backgroundImg {
  overflow: hidden;
  background: url("~@/assets/situation2/bg.png") no-repeat center;
  background-size: 100% 100%;
  background-attachment: fixed;
  width: 100%;
  height: 100%;
  position: relative;
}
.container {
  width: 1920px;
  height: 1080px;
  background: url("~@/assets/situation2/bg.png") no-repeat;
  background-size: 100% 100%;
  position: relative;
}
//圆点
.yuan {
  position: absolute;
  top: 213px;
  left: 700px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
//悬浮效果部分
.hoverBox {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 213px;
  left: 730px;
}
.yuan2 {
  position: absolute;
  top: 300px;
  left: 600px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox2 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 300px;
  left: 630px;
}
.yuan3 {
  position: absolute;
  top: 300px;
  left: 800px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox3 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 300px;
  left: 830px;
}
.yuan4 {
  position: absolute;
  top: 365px;
  left: 830px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox4 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 365px;
  left: 860px;
}
.yuan5 {
  position: absolute;
  top: 380px;
  left: 675px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox5 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 380px;
  left: 705px;
}
.yuan6 {
  position: absolute;
  top: 500px;
  left: 600px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox6 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 500px;
  left: 630px;
}
.yuan7 {
  position: absolute;
  top: 550px;
  left: 800px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox7 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 550px;
  left: 830px;
}
.yuan8 {
  position: absolute;
  top: 550px;
  left: 1060px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox8 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 550px;
  left: 1090px;
}
.yuan9 {
  position: absolute;
  top: 500px;
  left: 1270px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox9 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 500px;
  left: 1300px;
}
.yuan10 {
  position: absolute;
  top: 370px;
  left: 1200px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox10 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 370px;
  left: 1230px;
}
.yuan11 {
  position: absolute;
  top: 370px;
  left: 1060px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox11 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 370px;
  left: 1090px;
}
.yuan12 {
  position: absolute;
  top: 300px;
  left: 1060px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox12 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 300px;
  left: 1090px;
}
.yuan13 {
  position: absolute;
  top: 290px;
  left: 1260px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox13 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 290px;
  left: 1290px;
}
.yuan14 {
  position: absolute;
  top: 210px;
  left: 1160px;
  color: rgb(247, 242, 0);
  font-size: 40px;
}
.hoverBox14 {
  color: white;
  border: 3px solid rgb(45, 224, 255);
  width: 136px;
  height: 150px;
  position: absolute;
  top: 210px;
  left: 1190px;
}
.what {
  color: white;
  font-size: 14px;
  font-weight: 600;
  margin-top: 0px;
}
.mainTitle {
  color: white;
  position: absolute;
  top: -32px;
  left: 850px;
  font-size: 40px;
  font-weight: 600;
}
.time {
  color: white;
  position: absolute;
  top: 10px;
  left: 40px;
  font-size: 20px;
  font-weight: 600;
}
.router {
  color: white;
  position: absolute;
  cursor: pointer;
  top: 10px;
  left: 1800px;
  font-size: 20px;
  font-weight: 600;
}
//设备统计-有颜色的底框
.equipment {
  //border: 1px solid white;
  position: absolute;
  // background-color: rgba(13, 66, 103, 0.525);
  top: 120px;
  left: 70px;
  width: 400px;
  height: 260px;
}
.ggjd {
  position: absolute;
  top: 40px;
  left: 20px;
}
.byjd {
  position: absolute;
  top: 40px;
  left: 200px;
}
.nodeStat {
  position: absolute;
  text-align: left;
  color: #ccefff;
}
.cloudNodeStat {
  top: 72px;
  left: 100px;
}
.edgeNodeStat {
  top: 72px;
  left: 280px;
}
.nodeStatNum {
  margin: 0;
  line-height: 1;
  font-size: 44px;
  font-weight: 800;
  color: #ffffff;
  text-transform: uppercase;
  text-shadow: 0 0 10px rgba(110, 190, 255, 0.45);
}
.nodeStatText {
  margin: 2px 0 0;
  line-height: 1;
  font-size: 16px;
  font-weight: 600;
  color: rgba(191, 225, 255, 0.85);
  text-shadow: 0 0 8px rgba(110, 190, 255, 0.25);
}
.nodeStatUnit {
  font-size: 16px;
  font-weight: 600;
}
//设备统计标题背景图
.title {
  position: absolute;
  width: 400px;
  height: 40px;
  top: 80px;
  left: 70px;
}
.equipmentTitle {
  position: absolute;
  top: 65px;
  left: 230px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  // font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
.equipmentSum {
  color: rgb(45, 224, 255);
  margin-left: 20px;
  font-size: 18px;
  font-weight: 600;
}
//设备统计-用户设备
.UserEquipment {
  background-color: rgba(173, 255, 254, 0.071);
  /*  margin-top: 20px;
  margin-left: 20px; */
  position: absolute;
  //top: 100px;
  margin-left: 20px;
  top: 50px;
  left: 0px;
  width: 160px;
  height: 100px;
}
.UserEquipmentNum {
  color: white;
  font-size: 20px;
  font-weight: 600;
  padding-top: 0px;
  text-align: center;
}
.UserEquipmentTitle {
  color: rgb(45, 224, 255);
  font-size: 16px;
  font-weight: 600;
  border-top: 2px solid rgb(45, 224, 255);
  padding-top: 14px;
  text-align: center;
  width: 100px;
  margin-left: 30px;
  margin-top: -7px;
}
//设备统计-边缘设备
.EdgeEquipment {
  background-color: rgba(173, 255, 254, 0.071);
  /* margin-top: 20px;
  margin-left: 20px; */
  position: absolute;
  //top: 100px;
  margin-left: 20px;
  top: 50px;
  left: 170px;
  width: 160px;
  height: 100px;
}
.EdgeEquipmentNum {
  color: white;
  font-size: 20px;
  font-weight: 600;
  padding-top: 0px;
  text-align: center;
}
.EdgeEquipmentTitle {
  color: rgb(45, 224, 255);
  font-size: 16px;
  font-weight: 600;
  border-top: 2px solid rgb(45, 224, 255);
  padding-top: 14px;
  text-align: center;
  width: 100px;
  margin-left: 30px;
  margin-top: -7px;
}
//设备统计-中心云
.CenterCloud {
  position: absolute;
  top: 160px;
  left: 0px;
  color: rgb(45, 224, 255);
  margin-left: 20px;
  font-size: 18px;
  font-weight: 600;
}
.CenterCloudBox {
  background-color: rgba(173, 255, 254, 0.071);
  position: absolute;
  margin-left: 10px;
  top: 160px;
  left: 90px;
  width: 250px;
  height: 85px;
}
.EquipmentNum {
  color: rgb(45, 224, 255);
  font-size: 16px;
  font-weight: 600;
  //padding-bottom: -10px;
  margin-left: 10px;
  margin-bottom: 0;
}
.CenterCloudNum {
  color: white;
  font-size: 18px;
  font-weight: 600;
  margin-right: 10px;
}
.BrokeNum {
  color: rgb(45, 224, 255);
  font-size: 16px;
  font-weight: 600;
  margin-top: 0px;
  margin-bottom: 0;
  margin-left: 10px;
}
.RunningDay {
  color: rgb(45, 224, 255);
  font-size: 16px;
  font-weight: 600;
  padding-top: 1px;
  margin-top: 0;
  margin-left: 10px;
}
//系统警告
.background2 {
  position: absolute;
  top: 450px;
  left: 70px;
  width: 400px;
  height: 250px;
  // background-color: rgba(13, 66, 103, 0.425);
}
.Warning {
  position: absolute;
  top: -16px;
  left: 0px;
}
.WarningFlowList {
  padding: 6px 10px 0 6px;
}
.WarningFlowItem {
  margin-bottom: 8px;
}
.WarningFlowName {
  margin: 0 0 4px;
  font-size: 13px;
  font-weight: 600;
  color: rgba(196, 216, 236, 0.86);
}
.WarningFlowBarWrap {
  position: relative;
  height: 3px;
  width: 320px;
  border-radius: 2px;
  background: linear-gradient(
    to right,
    rgba(30, 104, 194, 0.35),
    rgba(30, 104, 194, 0.75)
  );
}
.WarningFlowBarValue {
  position: absolute;
  left: 0;
  top: 0;
  height: 3px;
  border-radius: 2px;
  background: linear-gradient(90deg, #44c3ff, #5ef2ff);
  box-shadow: 0 0 5px rgba(76, 211, 255, 0.45);
}
.warningTopBar {
  background: linear-gradient(90deg, #f0b53a, #ffd56f);
  box-shadow: 0 0 6px rgba(240, 181, 58, 0.42);
}
.warningSecondBar {
  background: linear-gradient(90deg, #38d9ff, #78f7ff);
  box-shadow: 0 0 6px rgba(62, 224, 255, 0.4);
}
.warningBlueBar {
  background: linear-gradient(90deg, #3f90ff, #57c1ff);
  box-shadow: 0 0 6px rgba(73, 161, 255, 0.38);
}
.WarningFlowSpeed {
  margin: -4px 0 0 330px;
  line-height: 1;
  white-space: nowrap;
}
.WarningFlowSpeedNum {
  color: #2f89ec;
  font-size: 28px;
  font-weight: 700;
  font-style: italic;
  text-shadow: 0 0 6px rgba(74, 170, 255, 0.25);
}
.warningTopSpeed {
  color: #f0b53a;
  text-shadow: 0 0 6px rgba(240, 181, 58, 0.35);
}
.warningSecondSpeed {
  color: #35d6ff;
  text-shadow: 0 0 6px rgba(53, 214, 255, 0.35);
}
.warningBlueSpeed {
  color: #2f89ec;
  text-shadow: 0 0 6px rgba(74, 170, 255, 0.25);
}
.WarningFlowSpeedUnit {
  margin-top: 0;
  margin-left: 2px;
  color: rgba(108, 175, 236, 0.95);
  font-size: 12px;
  font-weight: 600;
  vertical-align: baseline;
}
.title2 {
  position: absolute;
  top: 400px;
  left: 70px;
  width: 400px;
  height: 40px;
}
.title8 {
  position: absolute;
  top: 400px;
  right: 70px;
  width: 400px;
  height: 40px;
}
.WarningTitle {
  position: absolute;
  top: 385px;
  left: 208px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  // font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
.TrafficTitle {
  position: absolute;
  top: 385px;
  right: 208px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  // font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
//资源余量
.background3 {
  position: absolute;
  top: 764px;
  left: 70px;
  width: 400px;
  height: 250px;
  // background-color: rgba(13, 66, 103, 0.25);
}
.Resource {
  position: absolute;
  top: -15px;
  left: -37px;
}
.title3 {
  position: absolute;
  top: 725px;
  left: 70px;
  width: 400px;
  height: 40px;
}
.ResourceTitle {
  position: absolute;
  top: 710px;
  left: 208px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  // font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
//节点健康
.Health {
  position: absolute;
  top: 0px;
  left: 0;
  width: 100%;
  height: 100%;
  border: 1px soild white;
}
.background4 {
  position: absolute;
  top: 764px; //加了60
  left: 550px;
  width: 870px;
  height: 250px;
  // background-color: rgba(13, 66, 103, 0.18);
}
.title4 {
  position: absolute;
  top: 725px;
  left: 600px;
  // width: 400px;
  height: 40px;
}
.HealthTitle {
  position: absolute;
  top: 710px;
  left: 930px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  // font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
.deviceListTable {
  width: 100%;
  height: 100%;
  color: #d2ebff;
  font-size: 17px;
}
.deviceListHead,
.deviceListRow {
  display: grid;
  grid-template-columns: 1.1fr 0.8fr 0.8fr 1fr 1.6fr;
  align-items: center;
  padding: 0 10px;
}
.deviceListHead {
  height: 40px;
  color: #b7dfff;
  font-weight: 700;
  background: rgba(18, 57, 98, 0.24);
}
.deviceListRow {
  height: 40px;
  color: rgba(205, 228, 252, 0.82);
  border-top: 1px solid rgba(88, 156, 220, 0.12);
}
.deviceListRow:nth-child(odd) {
  background: rgba(15, 46, 81, 0.18);
}
.domainCore {
  color: inherit;
  font-weight: inherit;
}
.domainEdge {
  color: inherit;
  font-weight: inherit;
}
//应用健康
.Application {
  position: absolute;
  top: 13px;
  left: 13px;
}
.background5 {
  position: absolute;
  top: 764px;
  left: 1005px;
  width: 380px;
  height: 250px;
  background-color: rgba(13, 66, 103, 0.25);
}
.title5 {
  position: absolute;
  top: 725px;
  left: 1005px;
  width: 400px;
  height: 40px;
}
.ApplicationTitle {
  position: absolute;
  top: 710px;
  left: 1050px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
//负载情况
.Load {
  position: absolute;
  top: 10px;
  left: -10px;
}
.LoadLatency {
  position: absolute;
  top: 10px;
  left: -10px;
}
.LoadTraffic {
  position: absolute;
  top: 10px;
  left: -10px;
}
.background6 {
  position: absolute;
  top: 450px; //原有基础加了70
  right: 70px; //原有基础加了10
  width: 400px;
  height: 250px;
  // background-color: rgba(13, 66, 103, 0.25);
}
.routerTriangle {
  position: absolute;
  top: 250px;
  left: 700px;
  width: 560px;
  height: 320px;
  pointer-events: none;
}
.routerLinksLayer {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}
.routerLinkLine {
  stroke: rgba(112, 198, 255, 0.92);
  stroke-width: 2.4;
  filter: drop-shadow(0 0 6px rgba(88, 186, 255, 0.6));
}
.routerLinkDelay {
  fill: rgba(206, 235, 255, 0.96);
  font-size: 14px;
  font-weight: 700;
  text-anchor: middle;
  paint-order: stroke;
  stroke: rgba(10, 42, 80, 0.8);
  stroke-width: 2px;
}
.routerNode {
  position: absolute;
  width: 84px;
  height: 84px;
  filter: drop-shadow(0 0 10px rgba(84, 176, 255, 0.48));
}
.routerNodeTop {
  top: 0;
  left: 238px;
}
.routerNodeLeft {
  top: 180px;
  left: 70px;
}
.routerNodeRight {
  top: 180px;
  right: 70px;
}
.routerNodeLabel {
  position: absolute;
  margin: 0;
  color: rgba(210, 236, 255, 0.96);
  font-size: 13px;
  font-weight: 700;
  text-align: center;
  text-shadow: 0 0 8px rgba(96, 184, 252, 0.45);
}
.routerNodeLabelTop {
  top: 88px;
  left: 215px;
  width: 130px;
}
.routerNodeLabelLeft {
  top: 268px;
  left: 46px;
  width: 130px;
}
.routerNodeLabelRight {
  top: 268px;
  right: 46px;
  width: 130px;
}
.background8 {
  position: absolute;
  top: 764px; //原有基础加了70
  right: 70px; //原有基础加了10
  width: 400px;
  height: 250px;
  // background-color: rgba(13, 66, 103, 0.25);
}
.topoPanel {
  position: absolute;
  top: 118px;
  left: 476px;
  width: 960px;
  height: 590px;
  overflow: hidden;
}
.topoSvg {
  width: 100%;
  height: 100%;
}
.topoCloudShapeMain,
.topoCloudShapeSub {
  fill: url(#cloudFill);
  stroke-width: 3.2;
}
.topoCloudShapeMain {
  stroke: rgba(66, 212, 230, 1);
  filter: url(#glowCloudInnerCyan);
}
.topoCloudShapeSub {
  stroke: rgba(82, 146, 220, 0.98);
  filter: url(#glowCloudInnerBlue);
}
.topoSvgLink {
  stroke: url(#linkLine);
  stroke-width: 2;
  filter: url(#glowSoft);
}
.topoNodeDot {
  fill: url(#nodeDot);
  filter: url(#glowSoft);
}
.topoNodeText {
  fill: rgba(234, 246, 255, 0.98);
  font-size: 38px;
  font-weight: 700;
  font-style: italic;
  text-anchor: middle;
  text-shadow: 0 0 12px rgba(95, 178, 248, 0.45);
}
.topoCloudTextMain {
  fill: #43d9ff;
  font-size: 50px;
  font-weight: 700;
  text-anchor: middle;
  text-shadow: 0 0 14px rgba(63, 217, 255, 0.52);
}
.topoCloudTextEdge {
  fill: #44dbff;
  font-size: 48px;
  font-weight: 700;
  text-anchor: middle;
  text-shadow: 0 0 12px rgba(63, 217, 255, 0.48);
}
.topoTerminalDot {
  fill: url(#nodeDot);
  filter: url(#glowSoft);
}
.topoTerminalText {
  fill: rgba(232, 244, 255, 0.97);
  font-size: 40px;
  font-weight: 700;
  font-style: italic;
  text-anchor: middle;
  text-shadow: 0 0 10px rgba(102, 187, 255, 0.44);
}
.title6 {
  position: absolute;
  top: 725px;
  right: 70px;
  width: 400px;
  height: 40px;
}

.LoadTitle {
  position: absolute;
  top: 710px;
  right: 208px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  // font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
.LoadNum {
  position: absolute;
  top: 870px;
  left: 1630px;
  font-size: 13px;
  color: rgb(255, 255, 255);
}
.LoadFont {
  position: absolute;
  top: 970px;
  left: 1635px;
  font-size: 16px;
  font-weight: 600;
  color: rgb(255, 255, 255);
}
//实时报警
.Nwarning {
  position: absolute;
  top: 10px;
  left: 15px;
  width: 350px;
  height: 700px;
}
.background7 {
  position: absolute;
  top: 127px; //原有基础加了10
  right: 70px; //原有基础加了60
  width: 400px;
  height: 513px;
  // background-color: rgba(13, 66, 103, 0.425);
}
.businessList {
  padding-top: 8px;
}
.businessEmptyTip {
  margin: 16px 8px;
  color: rgba(190, 220, 248, 0.9);
  font-size: 14px;
  text-align: center;
}
.businessEmptyTip.error {
  color: rgba(255, 154, 154, 0.95);
}
.businessCard {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
  padding: 12px 12px 10px 12px;
  border: 1px solid rgba(86, 170, 234, 0.45);
  background: rgba(11, 38, 74, 0.34);
  box-shadow: inset 0 0 10px rgba(66, 154, 224, 0.18);
}
.businessLeft {
  display: flex;
  align-items: center;
  width: 122px;
  margin-right: 16px;
}
.businessDot {
  width: 10px;
  height: 10px;
  border: 2px solid rgba(120, 207, 255, 0.75);
  border-radius: 50%;
  margin-right: 10px;
}
.businessName {
  margin: 0;
  color: #def0ff;
  font-size: 17px;
  font-weight: 700;
}
.businessMiddle {
  flex: 1;
}
.businessMiddle p {
  margin: 0;
  line-height: 1.3;
  color: rgba(201, 226, 248, 0.88);
  font-size: 13px;
}
.businessMiddle p span {
  display: inline-block;
  width: 62px;
  color: rgba(146, 191, 229, 0.85);
}
.businessMiddle p span.inlineGap {
  width: auto;
  margin-left: 16px;
}
.businessStatus {
  margin: 0 0 22px 10px;
  color: rgba(89, 167, 239, 0.96);
  font-size: 18px;
  font-weight: 700;
}

.title7 {
  position: absolute;
  top: 80px;
  right: 70px;
  width: 400px;
  height: 40px;
}
.NwarningTitle {
  position: absolute;
  top: 65px;
  right: 230px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  // font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
//实时报警-列表颜色
::v-deep.el-table .success-row {
  background: rgba(17, 53, 99, 0.486); //
}
::v-deep.el-table .nor {
  background: rgba(253, 231, 230, 0); //
}
::v-deep.el-table,
.el-table__expanded-cell {
  //表格下面
  background-color: transparent;
}
::v-deep.el-table tr {
  //表头字体
  //background-color: transparent!important;不知道是不是背景颜色
  font-family: "Gill Sans", sans-serif;
  color: white;
  font-size: 16px;
}
::v-deep.el-table--enable-row-transition .el-table__body td,
.el-table .cell {
  //表格内容
  //选中时候的颜色？
  background-color: transparent !important; //
  //background-color: rgba(94, 194, 255, 1);
  color: white;
  font-size: 15px;
  font-family: "Gill Sans", sans-serif;
}
//解决表头有空格问题
::v-deep.el-table {
  overflow-x: hidden;
  .el-table__header-wrapper {
    .el-table__header {
      width: calc(100% + 32px) !important;
    }
  }
  .el-table__body-wrapper {
    width: calc(100% + 16px) !important;
    .el-table__body {
      width: calc(100% + 16px) !important;
    }
  }
}
//表格横线
::v-deep .el-table th {
  border-color: transparent !important;
}
::v-deep .el-table td {
  border-color: transparent !important;
}
//去掉边框
::v-deep.el-table::before {
  height: 0px;
}
//报文实时数量
.num {
  position: absolute;
  top: 130px;
  left: 660px;
  font-size: 23px;
  font-weight: 500;
  color: white;
}
.danwei2 {
  position: absolute;
  top: 130px;
  left: 1180px; //1110
  font-size: 22px;
  font-weight: 600;
  color: white;
}
.count {
  position: absolute;
  top: 75px;
  left: 805px;
  width: 370px;
  height: 60px;
  color: white;
  font-size: 57px;
  font-weight: 600;
  text-align: center;
  //border: 1px solid white;
}
#box {
  position: absolute;
  top: 148px;
  left: 1155px;
  margin: 0 auto;
  width: 300px;
  height: 60px;
  line-height: 60px;
  overflow: hidden;
  padding-left: 30px;
  //border: 1px solid #ffffff;
  transition: all 0.5s;
  padding: 0;
}
.RollingNum {
  color: white;
  font-size: 57px;
  font-weight: 600;
  margin: 0;
  padding: 0;
}
.anim {
  transition: all 0.5s;
  margin: 0;
  padding: 0;
}
#con1 li {
  list-style: none;
  line-height: 60px; //
  height: 60px; //
  margin: 0;
  padding: 0;
}
</style>
