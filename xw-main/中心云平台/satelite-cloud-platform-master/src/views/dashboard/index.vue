<template>
  <div>
    <div class="firstRow">
    <div class="float">
      <div class="area">
        <img src='~@/assets/situation/cloud.png' class="img">
      </div>
      <div class="area">
        <p class="titleOne">边缘节点</p>
        <p class="titleTwo">{{ EdgeNodeNum }}</p>
      </div>
    </div>
    <div class="float">
      <div class="area">
        <img src='~@/assets/situation/clouds.png' class="img">
      </div>
      <div class="area">
        <p class="titleOne">控制节点</p>
        <p class="titleTwo">{{ CloudNodeNum }}</p>
      </div>
    </div>
    <div class="float">
      <div class="area">
        <img src='~@/assets/situation/docker.png' class="img">
      </div>
      <div class="area">
        <p class="titleOne">容器数量</p>
        <p class="titleTwo">{{ PodNum }}</p>
      </div>
    </div>
    <div class="float">
      <div class="area">
        <img src='~@/assets/situation/app.png' class="img">
      </div>
      <div class="area">
        <p class="titleOne">边缘应用</p>
      <p class="titleTwo">{{ MergeDeploymentNum }}</p>
      </div>
    </div>
    </div>
    <!-- 网络拓扑 -->
    <div class="health-monitor network-topology-section">
      <p class="titleOne-c">网络拓扑</p>
      <p class="topology-tip">每 5 秒自动刷新</p>
      <div class="rowSecond">
        <div id="topologyChart" style="width:100%;height:400px;" />
      </div>
    </div>
    <!-- 后加的 -->
    <div class="health-monitor">
      <p class="titleOne-c">健康状态监控</p>
      <div class="rowSecond">
        <p class="titleTwo-c">节点健康</p>
        <div class="chartOne" style="width:100%;height:500px;">
          <div id="myChart" style="width:100%;height:300px;float:left;" />
        </div>
      </div>
      <div class="rowSecond">
        <p class="titleTwo-c">应用健康</p>
        <div class="chartOne" style="width:100%;height:500px;">
          <div id="myChart2" style="width:100%;height:300px;float:left;" />
        </div>
      </div>
      <div class="rowSecond">
        <p class="titleTwo-c">资源情况</p>
        <div class="rowSresource">
          <p class="titleThree-c">CPU占用</p>
          <p class="titleFour-c">{{ CPU }}&nbsp;核</p>
        </div>
        <div class="rowSresource">
          <p class="titleThree-c">内存占用</p>
          <p class="titleFour-c">{{ Memory }}&nbsp;MB</p>
        </div>
      </div>
    </div>
    <!-- 容器监控 -->
    <div class="health-monitor">
      <p class="titleOne-c">容器监控</p>
      <div class="rowSecond">
         <p class="titleTwo-c">容器状态</p> <!--3个的-->
        <div class="chartOne" style="width:100%;height:500px;">
          <div id="myChart7" style="width:100%;height:300px;float:left;" />
        </div>
      </div>
      <div class="rowSecond">
        <p class="titleTwo-c">节点容器数量</p>
        <div class="chartOne" style="width:100%;height:260px;">
          <div id="myChart8" style="width:100%;height:260px;float:left;margin-left: 0%;margin-top: 5%;" />
        </div>
      </div>
      <div class="rowSecond">
        <p class="titleTwo-c">节点镜像数量</p>
        <div class="chartOne" style="width:100%;height:260px;">
          <div id="myChart9" style="width:100%;height:260px;float:left;margin-left: 0%;margin-top: 5%;" />
        </div>
      </div>
    </div>
    <!-- 数据简报 -->
    <div class="data-post">
      <div class="data-post-2">
        <p class="titleOne-d">数据简报</p>
      </div>
      <div class="chart">
        <p class="titleOne-11">{{ MergeNodeNum }}</p><!--  10000&nbsp;-->
        <p class="titleOne-12">节点数量</p>
        <div style="width:100%;height:400px;margin-top: -15%;">
          <div id="myChart3" style="width:100%;height:300px;" />
        </div>
      </div>
      <div class="chart">
        <p class="titleOne-11">{{ CPU }}&nbsp;核</p>
        <p class="titleOne-12">CPU占用</p>
        <div style="width:100%;height:400px;margin-top: -15%;">
          <div id="myChart4" style="width:100%;height:300px;float:left;" />
        </div>
      </div>
      <div class="chart">
        <p class="titleOne-11">{{ Memory }}&nbsp;MB</p>
        <p class="titleOne-12">内存占用</p>
        <div style="width:100%;height:400px;margin-top: -15%;">
          <div id="myChart5" style="width:100%;height:300px;float:left;" />
        </div>
      </div>
    </div>
    <div class="load-situation"><!-- 负载情况 -->
      <div class="load-situation-2">
        <p class="titleOne-l">负载情况</p>
      </div>
      <div style="width:100%;height:490px;">
        <div id="myChart6" style="width:100%;height:490px;float:left;" />
      </div>
      <p class="titleThree-l">资源池</p>
    </div>
  </div>
</template>
<script>
import { getDeploymentList, getNode, getNodeRes, getCloudNode, getPod, getMergeNoden, getAllCpuUsage, getAllMemUsage, getContainerStatus, getContainerInnodes, getContainerImage, getNetworkTopology } from '@/api/dashboard'
import { getNodePage } from '@/api/deviceManage'
export default {
  name: 'Dashboard',
  data() {
    return {
      myData: '',
      currentHour: null,
      timeArray: [],
      myChart: '',
      opinionData2: [
        { value: 0, name: '正常' },
        // { value: 0, name: '预警' },
        { value: 0, name: '离线' },
        { value: 0, name: '其他' }
      ],
      myChart2: '',
      opinionData3: [
        { value: 0, name: '正常' },
        // { value: 0, name: '预警' },
        { value: 0, name: '离线' },
        { value: 0, name: '其他' }
      ],
      myChart3: '',
      myChart6: '',
      opinionData6: [
        { value: 10 }
      ],
      radio: '',
      // api
      MergeNodeNum: 0,
      CloudNodeNum: 0,
      EdgeNodeNum: 0,
      PodNum: '',
      MergeDeploymentNum: '',
      CPU: 0,
      Memory: 0,
      LoadStatus: [
        { value: 10 }
      ],
      Data3: [],
      Data4: [],
      Data5: [],
      Data6: [ // 容器状态
        { value: 0, name: '就绪' },
        { value: 0, name: '停止' },
        { value: 0, name: '创建中' }
      ],
      Data7: [],
      Node: [],
      Data8: [],
      Node2: [],
      topologyChart: null,
      topologyTimer: null
    }
  },
  computed: {
    sidebar() {
      this.myData = this.$store.state.app.sidebar.opened // why.. 刷新
      return this.$store.state.app.sidebar
    },
  },
  watch: {
    sidebar(newValue, oldValue) {
      window.location.reload();
    }
  },
  created() {
    this.updateCurrentHour(); // 初始化时获取当前整点时间
    setInterval(this.updateCurrentHour, 3600000); // 每小时更新一次整点时间
 },
  mounted: function() {
    this.getMergeNodenUp()
    this.getAllCpuUsageUp()
    this.getAllMemUsageUp()
    // this.drawLine3()
    // this.drawLine4()
     this.drawLine8()
    //this.getMergeNode()
    this.getCoreCloudNode()
    this.refreshNodeCountsByApi()
    this.getPodNum()
    this.getMergeDeploymentNum()
    this.getNodeHealth()
    this.getDeploymentHealth()
    // this.getResStatus()
    this.getLoadStatus()
    //容器
    this.getContainerStatusUp()
    this.getContainerImageUp()
    this.getContainerInnodesUp()
    this.fetchNetworkTopology()
    this.topologyTimer = setInterval(this.fetchNetworkTopology, 5000)
  },
  beforeDestroy() {
    if (this.topologyTimer) {
      clearInterval(this.topologyTimer)
    }
  },
  methods: {
    updateCurrentHour() {
      const now = new Date();
      const hour = now.getHours();
      this.timeArray = Array.from({ length: 4 }, (_, index) => {
        const hourValue = (hour - (index * 6)) % 24;
        const formattedHour = hourValue < 0 ? hourValue + 24 : hourValue;
        return formattedHour + ':00';
      }).reverse();
    },
    // apin
    //容器
    getContainerStatusUp(){
      getContainerStatus().then(res =>{
        this.Data6[0].value = res.就绪
        this.Data6[1].value = res.停止
        this.Data6[2].value = res.创建中
        this.$nextTick(() => {
          this.drawLine7()
        })
      })
    },
    getContainerImageUp(){
      getContainerImage().then(res =>{
        for(let item in res){
          if(item != 'master'){
            this.Node2.push(item.substring(4, item.length))
          }else{
            this.Node2.push(item)
          }
          this.Data8.push(res[item])
        }
        console.log(this.Data8)
        this.$nextTick(() => {
          this.drawLine9()
        })
      })
    },
    getContainerInnodesUp(){
      getContainerInnodes().then( res =>{
        for(let item in res){
          if(item != 'master'){
            this.Node.push(item.substring(4, item.length))
          }else{
            this.Node.push(item)
          }
          this.Data7.push(res[item])
        }
        this.$nextTick(() => {
          this.drawLine8()
        })
      })
    },
    // 数据简报
    getMergeNodenUp() {
      this.updateCurrentHour()
      let data = {
        "step": 6
      }
      getMergeNoden(data).then( res=> {
        if (res && res.values && res.values.length > 0) {
          let len = res.values.length - 1
          this.Data3 = []
          for(let i=0; i<res.values.length; i++){
            this.Data3[i] = Number(res.values[i][1]) 
          }
        } else {
          this.Data3 = [this.MergeNodeNum, this.MergeNodeNum, this.MergeNodeNum, this.MergeNodeNum]
        }
        this.$nextTick(() => {
          this.drawLine3()
        })
      }).catch(() => {
        this.Data3 = [this.MergeNodeNum, this.MergeNodeNum, this.MergeNodeNum, this.MergeNodeNum]
        this.$nextTick(() => {
          this.drawLine3()
        })
      })
    },
    getAllCpuUsageUp() {
      this.updateCurrentHour()
      let data = {
        "step": 6
      }
      getAllCpuUsage(data).then( res=> {
        if (res && res.values && res.values.length > 0) {
          let len = res.values.length - 1
          this.CPU = Number(res.values[ len ][1]).toFixed(2)
          this.Data4 = []
          for(let i=0; i<res.values.length; i++){
            this.Data4[i] = Number(res.values[i][1]) 
          }
        } else {
          this.fillCpuFromNodeMetrics()
        }
        this.$nextTick(() => {
          this.drawLine4()
        })
      }).catch(() => {
        this.fillCpuFromNodeMetrics()
        this.$nextTick(() => {
          this.drawLine4()
        })
      })
    },
    getAllMemUsageUp() {
      this.updateCurrentHour()
      let data = {
        "step": 6
      }
      getAllMemUsage(data).then( res=> {
        if (res && res.values && res.values.length > 0) {
          let len = res.values.length - 1
          this.Memory = Number(res.values[ len ][1]).toFixed(2)
          this.Data5 = []
          for(let i=0; i<res.values.length; i++){
            this.Data5[i] = Number(res.values[i][1]) 
          }
        } else {
          this.fillMemFromNodeMetrics()
        }
        this.$nextTick(() => {
          this.drawLine5()
        })
      }).catch(() => {
        this.fillMemFromNodeMetrics()
        this.$nextTick(() => {
          this.drawLine5()
        })
      })
    },
    fillCpuFromNodeMetrics() {
      getNodeRes().then(res => {
        const value = Number(res && res.cpuUsage ? res.cpuUsage : 0)
        this.CPU = value.toFixed(2)
        this.Data4 = [value, value, value, value]
      }).catch(() => {
        this.CPU = '0.00'
        this.Data4 = [0, 0, 0, 0]
      })
    },
    fillMemFromNodeMetrics() {
      getNodeRes().then(res => {
        const value = Number(res && res.memoryUsage ? res.memoryUsage : 0)
        this.Memory = value.toFixed(2)
        this.Data5 = [value, value, value, value]
      }).catch(() => {
        this.Memory = '0.00'
        this.Data5 = [0, 0, 0, 0]
      })
    },
    // api
    getMergeNode() {
      // 废弃，由 refreshNodeCountsByApi 统一接管
    },
    getCoreCloudNode() {
      // 废弃，由 refreshNodeCountsByApi 统一接管
    },
    refreshNodeCountsByApi() {
      // 统一调用 deviceManage 用来展示表格的最稳定的后端接口 getNodePage
      getNodePage({ page: 1, number: 50 }).then((res) => {
        let edgeCount = 0;
        let masterCount = 0;
        const nodes = Array.isArray(res) ? res : [];
        
        nodes.forEach(node => {
          if (node.category === 'cloud') masterCount++;
          if (node.category === 'edge') edgeCount++;
        });
        
        this.EdgeNodeNum = edgeCount;
        this.CloudNodeNum = masterCount;
        this.MergeNodeNum = nodes.length; // 总节点数

        this.Data3 = [this.MergeNodeNum, this.MergeNodeNum, this.MergeNodeNum, this.MergeNodeNum];
        this.$nextTick(() => {
          this.drawLine3();
        });
      });
    },
    getPodNum() {
      getPod().then(res => {
        this.PodNum = res.length
      })
    },
    getMergeDeploymentNum() {
      getDeploymentList().then(res => {
        this.MergeDeploymentNum = res.length
      })
    },
    getNodeHealth() {
      getNode().then(res => {
        for (let i = 0; i < res.length; i++) {
          if (res[i].status === 'Ready') {
            this.opinionData2[0].value++
          }
        }
        this.$nextTick(() => {
          this.drawLine()
        })
      })
    },
    getDeploymentHealth() {
      getDeploymentList().then(res => {
        for (let i = 0; i < res.length; i++) {
          if (res[i].replicasStatus === 'Ready') {
            this.opinionData3[0].value++
          }
        }
        this.$nextTick(() => {
          this.drawLine2()
        })
      })
    },
    getResStatus() {
      getNodeRes().then(res => {
        //console.log('资源情况', res)
        this.CPU = res.cpuCapacity
        this.Memory = res.memoryCapacity
      })
    },
    getLoadStatus() {
      getNodeRes().then(res => {
        this.LoadStatus[0].value = parseInt(((res.cpuPercent + res.memoryPercent) / 2) * 100)
        this.$nextTick(() => {
          this.drawLine6()
        })
      })
    },
    // 网络拓扑（从后端直接获取真实 topology.json 数据并且动态高亮最近一次调度路径）
    fetchNetworkTopology() {
      // 增加时间戳防止请求被浏览器缓存
      const t = Date.now();
      const params = { _t: t };
      Promise.all([
        getNetworkTopology(params), // 使用新的 API 路径去获取纯正 topology.json
        fetch(`/deploy/list?t=${t}`, { cache: 'no-store' }).then(res => res.json()).catch(() => null)
      ])
      .then(([topoRes, deployRes]) => {
          // topology.json 的结构是 { topo: { nodes: [...], links: [...] } }
          const payload = topoRes && topoRes.topo ? topoRes.topo : {}
          const nodes = Array.isArray(payload.nodes) ? payload.nodes : []
          const latency = Array.isArray(payload.links) ? payload.links : []
          
          // 解析最后一个调度路径
          let lastPath = '';
          if (deployRes) {
            const listData = deployRes.data || deployRes.list || deployRes;
            if (Array.isArray(listData) && listData.length > 0) {
              const validLogs = listData.filter(x => x && x.transmissionPath && x.transmissionPath !== '无需迁移');
              // 按时间戳进行升序排列，拿到最后一条就是最新的一条
              validLogs.sort((a, b) => Number(a.timestamp || 0) - Number(b.timestamp || 0));
              if (validLogs.length > 0) {
                lastPath = validLogs[validLogs.length - 1].transmissionPath;
              }
            }
          }

          this.$nextTick(() => {
            this.drawNetworkTopology(nodes, latency, lastPath)
          })
        })
        .catch(err => {
          console.error('获取网络拓扑或调度列表失败:', err)
          this.$nextTick(() => {
            this.drawNetworkTopology([], [], '')
          })
        })
    },
    drawNetworkTopology(nodes, latency, lastPath) {
      const chartDom = document.getElementById('topologyChart')
      if (!chartDom) return
      if (!this.topologyChart) {
        this.topologyChart = this.$echarts.init(chartDom)
      }
      const nodeNames = nodes.map((n, i) => (typeof n === 'object' ? (n.name || n.id || '节点' + i) : String(n)))
      const graphNodes = nodeNames.map(name => ({ name }))
      const links = []
      
      // 创建 ID 到 Name 的映射
      const idToName = {};
      nodes.forEach((n, i) => {
        let name = typeof n === 'object' ? (n.name || n.id || '节点' + i) : String(n);
        // 记录 ID 映射关系，如果没传 ID 则默认用索引
        const nid = (typeof n === 'object' && n.id !== undefined) ? n.id : i;
        idToName[nid] = name;
      });

      // 根据动态的 lastPath 计算哪些边需要高亮
      let highlightedEdges = [];
      if (lastPath) {
        // "dep-center -> direct -> dep-edge2" 过滤无用的提示词
        const parts = lastPath.split(/->|- >| - >/).map(s => s.trim()).filter(s => s && s !== 'direct' && s !== '无需迁移');
        for (let i = 0; i < parts.length - 1; i++) {
          highlightedEdges.push(`${parts[i]}_${parts[i+1]}`);
          highlightedEdges.push(`${parts[i+1]}_${parts[i]}`); // 无向图双向比对
        }
      }
      
      // topology.json 中的 links 为对象数组
      if (Array.isArray(latency)) {
        latency.forEach(link => {
          // 适配旧矩阵结构也会传下来的逻辑
          if(Array.isArray(link)) return; // 忽略旧矩阵格式

          let sourceName = idToName[link.srcId] || link.source || `node_${link.srcId}`;
          let targetName = idToName[link.dstId] || link.target || `node_${link.dstId}`;
          const val = link.delay !== undefined ? link.delay : link.value;

          const edgeKey = `${sourceName}_${targetName}`;
          const isHighlighted = highlightedEdges.includes(edgeKey);
          
          links.push({ 
            source: sourceName, 
            target: targetName, 
            value: val,
            lossRate: link.lossRate,
            availableBandWidth: link.availableBandWidth,
            // 如果状态为1则高亮为红色粗线，否则为正常蓝色细线
            lineStyle: isHighlighted ? { color: '#ff4d4f', width: 4 } : { color: '#57befa', width: 2 }
          })
        });
      }
      this.topologyChart.setOption({
        tooltip: {
          formatter: params => {
            if (params.dataType === 'edge') {
              let lr = params.data.lossRate !== undefined ? params.data.lossRate : 'N/A';
              let bw = params.data.availableBandWidth !== undefined ? params.data.availableBandWidth : 'N/A';
              return `${params.data.source} ↔ ${params.data.target}<br/>时延: ${params.data.value} ms<br/>丢包率: ${lr}<br/>可用带宽: ${bw} Mbps`;
            }
            return params.name
          }
        },
        series: [{
          type: 'graph',
          layout: 'force',
          roam: true,
          symbolSize: 45,
          draggable: true,
          edgeSymbol: ['circle', 'arrow'],
          edgeSymbolSize: [2, 6],
          data: graphNodes,
          links: links,
          edgeLabel: {
            show: true,
            color: 'inherit',
            fontSize: 12,
            formatter: params => `${params.data.value} ms`
          },
          label: { show: true, position: 'bottom' },
          force: {
            repulsion: 300,
            edgeLength: 120
          },
          itemStyle: { color: '#57befa', borderColor: '#fff', borderWidth: 2 }
        }]
      }, true)
    },
    // others
    drawLine() {
      this.myChart = this.$echarts.init(document.getElementById('myChart'))
      this.myChart.setOption({
        grid: { containLabel: true },
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b} : {d}%'
        },
        color: ['#57befa', 'rgb(255, 107, 144)', 'rgb(250, 177, 82)', 'rgb(108, 147, 253)'],
        legend: [
          {
            x: '10px',
            y: '100px',
            icon: 'circle',
            itemGap: 50,
            textStyle: {
              rich: {
                a: {
                  align: 'left',
                  color: 'rgb(143, 143, 143)',
                  padding: [11, 0, 11, 0],
                  fontSize: 15
                },
                b: {
                  color: 'rgb(124, 124, 124)',
                  fontSize: 18,
                  fontWeight: 600
                }
              }
            },
            data: ['正常', '离线'],
            formatter: e => {
              var data = this.opinionData2
              var value = ''
              data.forEach(el => {
                if (e === el.name) value = el.value
              })
              return '{b|' + value + '}' + '\n' + ' ' + '{a|' + e + '}'
            }
          },
          {
            x: '10px',
            y: '180px',
            icon: 'circle',
            itemGap: 50,
            textStyle: {
              rich: {
                a: {
                  align: 'left',
                  color: 'rgb(143, 143, 143)',
                  padding: [11, 0, 11, 0],
                  fontSize: 15
                },
                b: {
                  color: 'rgb(124, 124, 124)',
                  fontSize: 18,
                  fontWeight: 600
                }
              }
            },
            data: ['其他'],
            formatter: e => {
              var data = this.opinionData2
              var value = ''
              data.forEach(el => {
                if (e === el.name) value = el.value
              })
              return '{b|' + value + '}' + '\n' + ' ' + '{a|' + e + '}'
            }
          }
        ],
        series: [
          {
            name: '节点健康',
            type: 'pie',
            radius: ['40%', '60%'],
            avoidLabelOverlap: false,
            center: ['70%', '50%'],
            label: {
              show: false,
              position: 'center'
            },
            itemStyle: {
              emphasis: {
                shadowBlur: 7,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)',
                label: {
                  show: true,
                  fontSize: 40,
                  fontWeight: 'bold'
                }
              },
              color: function(params) {
                // 自定义圆环颜色
                var colorList = ['#57befa', 'rgb(255, 107, 144)', 'rgb(250, 177, 82)', 'rgb(108, 147, 253)']
                return colorList[params.dataIndex]
              }
            },
            data: this.opinionData2
          }
        ]
      })
    },
    drawLine2() {
      this.myChart2 = this.$echarts.init(document.getElementById('myChart2'))
      this.myChart2.setOption({
        grid: { containLabel: true },
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b} : {d}%'
        },
        color: ['#57befa', 'rgb(255, 107, 144)', 'rgb(250, 177, 82)', 'rgb(108, 147, 253)'],
        legend: [
          {
            x: '10px',
            y: '100px', // top: '0',
            icon: 'circle',
            itemGap: 50,
            textStyle: {
              rich: {
                a: {
                  align: 'left',
                  color: 'rgb(143, 143, 143)',
                  padding: [11, 0, 11, 0],
                  fontSize: 15
                },
                b: {
                  color: 'rgb(124, 124, 124)',
                  fontSize: 18,
                  fontWeight: 600
                }
              }
            },
            data: ['正常', '离线'],
            formatter: e => {
              var data = this.opinionData3
              var value = ''
              data.forEach(el => {
                if (e === el.name) value = el.value
              })
              return '{b|' + value + '}' + '\n' + ' ' + '{a|' + e + '}'
            }
          },
          {
            x: '10px',
            y: '180px',
            icon: 'circle',
            itemGap: 50,
            textStyle: {
              rich: {
                a: {
                  align: 'left',
                  color: 'rgb(143, 143, 143)',
                  padding: [11, 0, 11, 0],
                  fontSize: 15
                },
                b: {
                  color: 'rgb(124, 124, 124)',
                  fontSize: 18,
                  fontWeight: 600
                }
              }
            },
            data: ['其他'],
            formatter: e => {
              var data = this.opinionData3
              var value = ''
              data.forEach(el => {
                if (e === el.name) value = el.value
              })
              return '{b|' + value + '}' + '\n' + ' ' + '{a|' + e + '}'
            }
          }
        ],
        series: [
          {
            name: '应用健康',
            type: 'pie',
            radius: ['40%', '60%'],
            avoidLabelOverlap: false,
            center: ['70%', '50%'],
            label: {
              show: false,
              position: 'center'
            },
            itemStyle: {
              emphasis: {
                shadowBlur: 7,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)',
                label: {
                  show: true,
                  fontSize: 40,
                  fontWeight: 'bold'
                }
              },
              color: function(params) {
                // 自定义圆环颜色
                var colorList = ['#57befa', 'rgb(255, 107, 144)', 'rgb(250, 177, 82)', 'rgb(108, 147, 253)']
                return colorList[params.dataIndex]
              }
            },
            data: this.opinionData3
          }
        ]
      })
    },
    drawLine6() {
      this.myChart6 = this.$echarts.init(document.getElementById('myChart6'))
      this.myChart6.setOption({
        series: [
          {
            startAngle: 200, // 仪表盘起始角度,默认 225。圆心 正右手侧为0度，正上方为90度，正左手侧为180度。
            endAngle: -20, // 仪表盘结束角度,默认 -45
            splitNumber: 8, // 分隔段数
            radius: '70%',
            type: 'gauge',
            axisLine: {
              lineStyle: {
                width: 30,
                color: [
                  [0.25, '#57befa'],
                  [0.75, 'rgb(250, 177, 82)'],
                  [1, 'rgb(255, 107, 144)']
                ]
              }
            },
            pointer: {
              itemStyle: {
                color: 'inherit'
              }
            },
            axisTick: {
              distance: -30,
              length: 8,
              lineStyle: {
                color: '#fff',
                width: 2
              }
            },
            splitLine: {
              distance: -30,
              length: 30,
              lineStyle: {
                color: '#fff',
                width: 4
              }
            },
            axisLabel: {
              color: 'inherit',
              distance: 40,
              fontSize: 20
            },
            detail: {
              valueAnimation: true,
              formatter: '{value} %',
              color: 'inherit'
            },
            data: this.LoadStatus // this.opinionData6
          }
        ]
      })
    },
    drawLine3() {
      this.myChart3 = this.$echarts.init(document.getElementById('myChart3'))
      this.myChart3.setOption({
        tooltip: {
          trigger: 'axis'
        },
        grid: {
          left: '5%',
          // right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          axisLine: {
            lineStyle: {
              color: 'rgb(173, 173, 173)'
            }
          },
          data: this.timeArray//['0', '8', '16', '23']
        },
        yAxis: {
          type: 'value',
          show: false
        },
        series: [
          {
            name: '边缘节点',
            type: 'line',
            stack: 'Total',
            lineStyle: {
              color: '#70e2ff',
              width: 3
            },
            data: this.Data3
          }
        ]
      })
    },
    drawLine4() {
      this.myChart4 = this.$echarts.init(document.getElementById('myChart4'))
      this.myChart4.setOption({
        tooltip: {
          trigger: 'axis'
        },
        grid: {
          left: '6%',
          // right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          axisLine: {
            lineStyle: {
              color: 'rgb(173, 173, 173)'
            }
          },
          data: this.timeArray// ['0', '8', '16', '23']
        },
        yAxis: {
          type: 'value',
          show: false
        },
        series: [
          {
            name: 'CPU占用',
            type: 'line',
            stack: 'Total',
            lineStyle: {
              color: '#70e2ff',
              width: 3
            },
            data: this.Data4 //[1001, 5000, 3100, 6000]
          }
        ]
      })
    },
    drawLine5() {
      this.myChart5 = this.$echarts.init(document.getElementById('myChart5'))
      this.myChart5.setOption({
        tooltip: {
          trigger: 'axis'
        },
        grid: {
          left: '5%',
          // right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          axisLine: {
            lineStyle: {
              color: 'rgb(173, 173, 173)'
            }
          },
          data: this.timeArray// ['0', '8', '16', '23']
        },
        yAxis: {
          type: 'value',
          show: false
        },
        series: [
          {
            name: '内存占用',
            type: 'line',
            stack: 'Total',
            lineStyle: {
              color: '#70e2ff',
              width: 3
            },
            data: this.Data5//[17089, 21002, 13502, 23258]
          }
        ]
      })
    },
    drawLine7() {
      this.myChart7 = this.$echarts.init(document.getElementById('myChart7'))
      this.myChart7.setOption({
        grid: { containLabel: true },
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b} : {d}%'
        },
        color: ['#57befa', 'rgb(255, 107, 144)', 'rgb(250, 177, 82)'],
        legend: [
          {
            x: '10px',
            y: '100px',
            icon: 'circle',
            itemGap: 50,
            textStyle: {
              rich: {
                a: {
                  align: 'left',
                  color: 'rgb(143, 143, 143)',
                  padding: [11, 0, 11, 0],
                  fontSize: 15
                },
                b: {
                  color: 'rgb(124, 124, 124)',
                  fontSize: 18,
                  fontWeight: 600
                }
              }
            },
            data: ['就绪', '停止'],
            formatter: e => {
              var data = this.Data6
              var value = ''
              data.forEach(el => {
                if (e === el.name) value = el.value
              })
              return '{b|' + value + '}' + '\n' + ' ' + '{a|' + e + '}'
            }
          },
          {
            x: '10px',
            y: '180px',
            icon: 'circle',
            itemGap: 50,
            textStyle: {
              rich: {
                a: {
                  align: 'left',
                  color: 'rgb(143, 143, 143)',
                  padding: [11, 0, 11, 0],
                  fontSize: 15
                },
                b: {
                  color: 'rgb(124, 124, 124)',
                  fontSize: 18,
                  fontWeight: 600
                }
              }
            },
            data: ['创建中'],
            formatter: e => {
              var data = this.Data6
              var value = ''
              data.forEach(el => {
                if (e === el.name) value = el.value
              })
              return '{b|' + value + '}' + '\n' + ' ' + '{a|' + e + '}'
            }
          }
        ],
        series: [
          {
            name: '容器状态',
            type: 'pie',
            radius: ['40%', '60%'],
            avoidLabelOverlap: false,
            center: ['70%', '50%'],
            label: {
              show: false,
              position: 'center'
            },
            itemStyle: {
              emphasis: {
                shadowBlur: 7,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)',
                label: {
                  show: true,
                  fontSize: 40,
                  fontWeight: 'bold'
                }
              },
              color: function(params) {
                // 自定义圆环颜色
                var colorList = ['#57befa', 'rgb(255, 107, 144)', 'rgb(250, 177, 82)']
                return colorList[params.dataIndex]
              }
            },
            data: this.Data6
          }
        ]
      })
    },
    drawLine8() {
      this.myChart8 = this.$echarts.init(document.getElementById('myChart8'))
      this.myChart8.setOption({
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: [{
          type: 'category',
          data: this.Node,//['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
          axisTick: {
            alignWithLabel: true
          },
          axisLabel: {
		        interval: 0  //设置间隔为0
	        }
        }],
        yAxis: [{
          type: 'value'
        }],
        series: [{
          name: '节点容器数量',
          type: 'bar',
          barWidth: '55%',
          data: this.Data7,
        }]
      })
    },
    drawLine9() {
      this.myChart9 = this.$echarts.init(document.getElementById('myChart9'))
      this.myChart9.setOption({
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: [{
          type: 'category',
          data: this.Node2,//['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
          axisTick: {
            alignWithLabel: true
          },
          axisLabel: {
		        interval: 0  //设置间隔为0
	        }
        }],
        yAxis: [{
          type: 'value'
        }],
        series: [{
          name: '节点镜像数量',
          type: 'bar',
          barWidth: '55%',
          data: this.Data8,
        }]
      })
    },
  }
}
</script>

<style lang="less" scoped>
// file:///C:/Users/16529/Desktop/app.png
.area{
  float: left;
  width: 45%;
  height: 160px;
  margin-left: 5%;
}
.titleOne {
  color: #a0a0a0;
  font-size: 18px;
  font-weight: 600;
  margin-top: 30%;
  text-align: center;
}

.titleTwo {
  // color: #57befa;
  color: #5e5e5e;
  font-size: 26px;
  font-weight: 600;
  margin-top: -5%;
  text-align: center;
}
.img{
  width:60%;
  height: 100px;
  margin-left: 18%;
  margin-top: 18%;
}
.float{
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 22.8%;
  height: 160px;
  float: left;
  margin-left: 1.6%;
  margin-top: 1.5%;
}
.rowSecond{
  width: 30%;
  height: 210px; //height不能用%吗
  float: left;
  // border: 1px solid black;
  margin-left: 3%;
}
.rowAdd{
  width: 30%;
  height: 210px;
  float: left;
  border: 1px solid black;
  margin-left: 3%;
}
.firstRow::after{ //结束浮动
  content: '';
  display: block;
  clear: left;
}
.dashboard-container {
  background-color: #f2f2f2;
  height: 1080px;
  width: 1920px;
  position: absolute;
  top: 0px;
  left: 0px;
  overflow: hidden;
}

//增长减小的三角
.triangle-up {
  width: 0;
  height: 0;
  border: 50px solid transparent;
  border-width: 10px 10px;
  border-bottom-color: red;
  margin-top: -40px;
  margin-left: 150px;
}

.triangle-down {
  width: 0;
  height: 0;
  border: 50px solid transparent;
  border-width: 10px 10px;
  border-top-color: rgb(16, 214, 26);
  margin-top: -27px;
  margin-left: 150px;
}
//同比
.titleThree {
  color: #a0a0a0;
  margin-top: -26px;
  margin-left: 110px;
  font-size: 15px;
}

//百分之
.titleThree-1 {
  color: #a0a0a0;
  margin-top: -13px;
  margin-left: 180px;
  font-size: 15px;
}

.titleThree-1-down {
  color: #a0a0a0;
  margin-top: -26px;
  margin-left: 180px;
  font-size: 15px;
}
.add{
  background-color: white; //gray,
  width: 96%;
  height: 270px;
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  margin-top:1.5%;
  margin-left:1.5%;
}
// 网络拓扑区域
.network-topology-section {
  height: 480px !important;
}
.topology-tip {
  color: rgb(143, 143, 143);
  font-size: 12px;
  margin-top: -15px;
  padding-left: 1%;
}
//中间一行健康状态监控
.health-monitor {
  background-color: white; //gray,
  width: 96%;
  height: 290px;
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  margin-top:1.5%;
  margin-left:1.5%;
}
//中间一行文字设置
.titleOne-c {
  color: #3b3b3b;
  font-size: 15px;
  font-weight: 600;
  padding-top: 1%;
  padding-left: 1%;
}

.titleTwo-c {
  color: #3b3b3b;
  font-size: 16px;
  font-weight: 600;
  margin-top: -1%;
}
.rowSresource{
  width:43%;
  height: 150px;
  margin-left: 6%;
  margin-top: 5%;
  float: left;
  // border: 1px solid black;
}
.titleThree-c {
  color: rgb(143, 143, 143);
  margin-top:10% ;
  margin-left:5%;
  font-size: 15px;
}

.titleFour-c {
  color: rgb(78, 78, 78);
  margin-left: 5%;
  margin-top: 5%;
  font-size: 27px;
  font-weight: 600;
}

.titleFive-c {
  color: rgb(143, 143, 143);
  /* position: absolute;
  top: 286px;
  left: 1470px; */
  margin-left: 1265px;
  margin-top: -15px;
  font-size: 15px;
}
//节点健康图表的位置
.chartOne {
 margin-top: -15%;
}
//最下面一行数据简报
.data-post {
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 65%;
  height: 470px;
  float: left;
  margin-left: 1.5%;
  margin-top: 1.5%;
}

.data-post-2 {
  background-color: rgb(248, 248, 248);
  border-radius: 10px 10px 0px 0px;
  width: 100%;
  height: 50px;
  border-bottom: 1px solid rgba(207, 207, 207, 0.445);
  margin-top: -2%;
}

.titleOne-d {
  color: #3b3b3b;
  padding-top: 1%;
  padding-left: 3%;
  font-size: 18px;
  font-weight: 600;
}

.chart{
  width: 30%;
  height: 380px;
  // border: 1px solid rgba(207, 207, 207, 0.445);
  margin-left:2.6%;
  margin-top:2%;
  float: left;
}
.titleOne-11 {
  color: #57befa;
  text-align: center;
  margin-top: 6%;
  font-size: 26px;
}

.titleOne-12 {
  color: #3b3b3b;
  text-align: center;
  margin-top: -5%;
  font-size: 15px;
}

.titleOne-13 {
  color: #3b3b3b;
  font-size: 15px;
}

.titleOne-14 {
  color: rgb(243, 56, 72);
  font-size: 15px;
}
.titleOne-17 {
  color: rgb(243, 56, 72);
  font-size: 15px;
}
.titleOne-27 {
  color: rgb(16, 214, 26);
  font-size: 15px;
}
.titleOne-31 {
  color: #57befa;
  margin-top: 20px;
  margin-left: 150px;
  font-size: 26px;
}

.titleOne-32 {
  color: #3b3b3b;
 margin-top: -20px;
  margin-left: 155px;
  font-size: 15px;
}

.titleOne-33 {
  color: #3b3b3b;
  margin-top: -1px;
  margin-left: 100px;
  font-size: 15px;
}

.titleOne-34 {
  color: rgb(16, 214, 26);
  margin-top: -31px;
  margin-left: 160px;
  font-size: 15px;
}
.titleOne-37 {
  color: rgb(16, 214, 26);
  margin-top: -40px;
  margin-left: 240px;
  font-size: 23px;
  font-weight: 600;
}
//负载情况
.load-situation {
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 29%;
  height: 470px;
  float: left;
  margin-left: 1.8%;
  margin-top: 1.5%;
}
.titleThree-l {
  color: #686868;
  font-size: 15px;
  font-weight: 600;
  margin-top:80%;
  margin-left: 60%;
}

.titleOne-l {
  color: #3b3b3b;
  font-size: 18px;
  font-weight: 600;
  padding-top: 2%;
  padding-left: 5%;
}

.load-situation-2 {
  background-color: rgb(248, 248, 248); 
  width: 100%;
  height: 50px;
  margin-top: -4%;
  border-radius: 10px 10px 0px 0px;
  border-bottom: 1px solid rgba(207, 207, 207, 0.445);
}

::v-deep .el-radio__inner {
  border-radius: 2px;
  font-size: 30px;
}

.el-radio /deep/ .el-radio__label {
  font-size: 14px !important;
  color: rgb(143, 143, 143);
}

::v-deep .el-radio__input.is-checked .el-radio__inner::after {
  content: "";
  width: 10px;
  height: 5px;
  border: 1px solid white;
  border-top: transparent;
  border-right: transparent;
  text-align: center;
  display: block;
  position: absolute;
  top: 2px;
  left: 0px;
  //vertical-align: middle;
  transform: rotate(-45deg);
  border-radius: 0px;
  background: none;
}

.radio-l {
  position: absolute;
  top: 370px;
  left: 360px;
}</style>
