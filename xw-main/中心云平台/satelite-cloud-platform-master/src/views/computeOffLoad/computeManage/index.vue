<template>
  <el-card class="container">
    <el-steps :active="active" align-center finish-status="success" style="margin-bottom: 40px;margin-top: 60px;">
      <el-step title="集群总览" icon="el-icon-edit"></el-step>
      <el-step title="策略选择" icon="el-icon-edit"></el-step>
      <el-step title="任务结果" icon="el-icon-upload"></el-step>
    </el-steps>
    <div class="step-one" v-show="active == 0">
      <div>
          <div style="float:left;width:66%;height:820px;margin-left: 0.5%;margin-right: 1%;">
            <el-card style="width:100%;height:360px;">
              <p style="width: 100%; margin-top: 10px;margin-bottom: 20px;margin-left: 5px;float:left;z-index: 1;" size="medium"><b>边缘节点列表</b></p>
              <el-select v-model="value" placeholder="请选择集群" style="float:left;">
                <el-option
                  v-for="item in division"
                  :key="item.value"
                  :label="item.label"
                  :value="item.value">
                </el-option>
              </el-select>
              <el-button
                style="margin-left: 20px;"
                size="large"
                type="primary"
                @click="g"
              >查询</el-button>
              <el-button size="medium" @click="getlist">重置</el-button>
              <el-table
              stripe
              :data="tableData"
              style="width: 100%;overflow-y: auto;" height='250'>
              <el-table-column
                prop="name"
                label="节点名称">
              </el-table-column>
              <el-table-column
                prop="type"
                label="节点类型">
              </el-table-column>
              <el-table-column
                prop="ip"
                label="IP"
                min-width="100">
              </el-table-column>
            </el-table>
            </el-card>
            <el-card style="width:100%;height:600px;margin-top: 20px;">
              <p style="width: 200px; margin-top: 10px;margin-bottom: 20px;margin-left: 5px;float:left;z-index: 1;" size="medium"><b>网络拓扑</b></p>
              <p style="margin-left: 12px;color: #999;clear: both;">每 5 秒自动刷新</p>
              <div id="computeTopologyChart" style="width:100%;height:500px;"></div>
            </el-card>
          </div>
          <el-card style="width:32%;height:980px;overflow-y:auto;">
            <p style="width: 200px; margin-left: 5px;float:left;margin-bottom: 20px;" size="medium"><b>调度记录</b></p>       
            <el-card v-for="o in card" :key="o.id || o.timestamp || o.nodeName || o.destinationnode" style="width:100%;margin-bottom: 40px;margin-top: 40px;">
              <div style="margin-left: 30px;">
                <p>源节点：<span>{{ o.sourcenode || '' }}</span></p>
                <p>目的节点：<span>{{ o.destinationnode || '' }}</span></p>
                <p>计算节点：<span>{{ o.computenode || '' }}</span></p>
                <p>迁移路径：<span>{{ o.route || '' }}</span></p>
                <p>策略：<span>{{ o.strategy || '' }}</span></p>
                <p>优化值：<span>{{ o.relativeOptimizationParam || '' }}</span></p>
                <p>时间：<span>{{ o.timestampText || '' }}</span></p>
              </div>
            </el-card>
          </el-card>
      <el-button type="success" @click="active+=1" v-if="active == 0" style="margin-top: 24px;margin-left: 79%;">下一步，策略选择</el-button> 
      </div>
    </div>
    <div class="step-two" v-show="active == 1" style="margin-bottom: 26px;">
      <el-card style="width:70%;min-height:560px;margin:auto;justify-content: center;">
        <p style="width: 200px; margin-left: 10px;float:left;font-size: 22px;margin-top: 10px;"><b>策略选择</b></p>
        <hr style="width: 100%;margin-top: 60px;background-color: #a3a1a1;">
        <el-form>
            <el-form-item style="margin-left: 25%;margin-top: 3%;">
              <div style="display: flex;align-items: center;">
                <p style="font-size: 21px;width: 180px;"><b>◉ 源节点:</b></p>
                <el-select v-model="sourceNode" placeholder="请选择源节点" style="width: 220px;margin-left: 0.2%;">
                  <el-option
                    v-for="item in allNodes"
                    :key="'src-' + item.name"
                    :label="item.name"
                    :value="item.name">
                  </el-option>
                </el-select>
              </div>
            </el-form-item>
            <el-form-item style="margin-left: 25%;margin-top: 3%;">
              <div style="display: flex;align-items: center;">
                <p style="font-size: 21px;width: 180px;"><b>◉ 目标节点:</b></p>
                <el-select v-model="targetNode" placeholder="请选择目标节点" style="width: 220px;margin-left: 0.2%;">
                  <el-option
                    v-for="item in allNodes"
                    :key="'dst-' + item.name"
                    :label="item.name"
                    :value="item.name">
                  </el-option>
                </el-select>
              </div>
            </el-form-item>
            <el-form-item style="margin-left: 25%;margin-top: 3%;">
              <div style="display: flex;align-items: center;">
              <p style="font-size: 21px;width: 180px;"><b>◉ 上传计算任务:</b></p>
              <input type="file" ref="fileInput" style="font-size: 16.6px;margin-left: 0.2%;">
            </div>
            </el-form-item>
        </el-form>
        <p style="margin-top: 0%;margin-bottom: 2%;margin-left: 25%;font-size: 21px;"><b>◉ 策略详细配置：</b></p>
        <div style="margin-left: 26%;">
          <el-radio-group v-model="strategyRadio">
            <div style="display: flex; align-items: center; margin-bottom: 15px;">
              <el-radio label="1" border style="width: 200px; font-size: 18px;"><b>时延优先调度策略</b></el-radio>
              <el-radio label="2" border style="width: 200px; font-size: 18px; margin-left: 20px;"><b>算力优先调度策略</b></el-radio>
            </div>
            <div style="display: flex; align-items: center;">
              <el-radio label="3" border style="width: 200px; font-size: 18px;"><b>能耗优先调度策略</b></el-radio>
              <el-radio label="4" border style="width: 200px; font-size: 18px; margin-left: 20px;"><b>负载优先调度策略</b></el-radio>
            </div>
          </el-radio-group>
        </div>
        <hr style="width: 100%;margin-top: 39px;background-color: #a3a1a1;">
        <el-button type="primary" @click="prev" v-if="active == 1" class="custom-button1">上一步</el-button>
        <el-button type="success" @click="confirm" v-if="active == 1" class="custom-button">提交并查看结果</el-button> 
      </el-card>
    </div>
    <div class="step-four" v-show="active == 2" style="margin-bottom: 26px;">
      <el-card style="width:60%;height:580px;margin:auto;">
        <p style="width: 200px; margin-left: 10px;float:left;font-size: 22px;" size="large"><b>任务结果</b></p>
        <hr style="width: 100%;margin-top: 60px;background-color: #a3a1a1;">
        <div style="margin-top: 3%;margin-left: 12%;display: flex;">
          <p style="margin-right: 3%;">计算任务执行节点:</p>
          <p>{{ this.computednode }}</p>
        </div>
        <div style="margin-top: 0.2%;margin-left: 12%;display: flex;">
          <p style="margin-right: 3%;">计算任务数据量:</p>
          <p>{{ fileSize }}字节</p>
        </div>
        <div style="margin-top: 0.2%;margin-left: 12%;display: flex;">
          <p style="margin-right: 2%;">计算任务执行结果：</p>
          <img :src="base64Image" alt="Base64 Image" class="scaled-image">
        </div>
        <hr style="width: 100%;margin-top:10px;background-color: #a3a1a1;">
        <!-- <el-button type="primary" @click="prev" v-if="active == 2" style="margin-top: 10px;margin-left: 75%;">上一步</el-button> -->
        <el-button type="success" @click="ql" v-if="active == 2" style="margin-top: 6px;margin-left: 72%;">返回首页</el-button> 
      </el-card>
    </div>
  </el-card>
</template>

<script>
import MyContainer from '@/components/Layout01/MyContainer.vue'
import MyHeader from '@/components/Layout01/MyHeader.vue'
import MyMain from '@/components/Layout01/MyMain.vue'
import axios from 'axios';
import { parse } from 'path-to-regexp'
import VueSlider from 'vue-slider-component'
import 'vue-slider-component/theme/antd.css'
import { getNetworkTopology } from '@/api/dashboard'
import { getSTK, getColony, getInferenceWeight, submitInferenceQueue, queryInferenceQueueResult } from '@/api/computeManage'
export default {
  name: 'ComputeManage',
  components: {
    VueSlider,
    MyContainer,
    MyHeader,
    MyMain
  },
  data() {
    return {
      auxiliaryData:null,
      fileSize:'',
      base64Image:'',
      base64Image01:'',
      imageBinaryData: null,
      division: [{
          value: '1',
          label: '集群1'
        }, {
          value: '2',
          label: '集群2'
        }, {
          value: '3',
          label: '集群3'
        }],
      value:'',
      divisonResponse:{},
      filteredData: {},
      card:[],
      card1:[],
      computednode:'',
      one:'',
      two:'',
      three:'',
      four:'',
      targetNode: '',
      sourceNode: '',
      fileList: [],
      task1:'',
      task2:'',
      task3:'',
      task4:'',
      data:[],
      active: 0,
      strategyRadio: '1',
      imagedata: '',
      fileList: [],
      formData: {},
      dialogImageUrl: '',
      dialogVisible: false,
      result: require('@/assets/Calculateuninstallation/result.png'),
      elpercentage:"0",
      TaskRequest: false,
      viewresult: false,
      task:'',
      topologyChart: null,
      topologyTimer: null,
      dialogImageUrl: '',
      dialogVisible: false,
      tableData_t:[],
      tableData: [],
      
    }
  },
  created() { 
    this.getlist()
    const hasExecuted = sessionStorage.getItem('hasExecuted');
    if (hasExecuted!== 'true') {
      this.migrate();
      sessionStorage.setItem('hasExecuted', true);
    }else{
      const stored = JSON.parse(localStorage.getItem('migratecard')) || [];
      this.card = Array.isArray(stored)
        ? stored.map((row) => ({
            ...row,
            destinationnode: row.destinationNode ?? '',
            computenode: row.nodeName ?? '',
          }))
        : [];
    }
  },
  computed:{
    allNodes() {
      // 包含中心云节点 + 所有边缘节点
      const hasCenter = this.tableData.some(n => n.name === 'dep-center')
      if (hasCenter) return this.tableData
      return [{ name: 'dep-center', type: '中心节点', ip: '' }, ...this.tableData]
    }
  },
  watch: {
    card: {
      handler(val) {
        if (!val || !val.length) return;
        val.forEach((o, i) => {
          console.log(`[调度记录 o] #${i}`, o);
        });
      },
      deep: true,
      immediate: true
    }
  },
  mounted() { 
    this.fetchNetworkTopology();
    this.topologyTimer = setInterval(() => {
      this.fetchNetworkTopology();
    }, 5000);
    setInterval(() => {
      this.migrate();
    }, 10 * 60 * 1000); // 每10分钟执行一次
    for (var i = 0; i <= 100; i++) {
      this.data.push(i.toString()+'%');
    }
  },
  beforeDestroy() {
    if (this.topologyTimer) {
      clearInterval(this.topologyTimer)
      this.topologyTimer = null
    }
    if (this.topologyChart) {
      this.topologyChart.dispose()
      this.topologyChart = null
    }
  },
  methods: {
    fetchNetworkTopology() {
      // 增加时间戳参数绕过浏览器缓存
      const params = { _t: new Date().getTime() }
      getNetworkTopology(params)
        .then((topoRes) => {
          const payload = topoRes && topoRes.topo ? topoRes.topo : {}
          const nodes = Array.isArray(payload.nodes) ? payload.nodes : []
          const latency = Array.isArray(payload.links) ? payload.links : []
          console.log(`[Topo] Fetched nodes: ${nodes.length}, links: ${latency.length}`);
          this.$nextTick(() => {
            this.drawNetworkTopology(nodes, latency)
          })
        })
        .catch((err) => {
          console.error('获取网络拓扑失败:', err)
          this.$nextTick(() => {
            this.drawNetworkTopology([], [])
          })
        })
    },
    drawNetworkTopology(nodes, latency) {
      const chartDom = document.getElementById('computeTopologyChart')
      if (!chartDom) return
      if (!this.topologyChart) {
        this.topologyChart = this.$echarts.init(chartDom)
      }

      const nodeNames = nodes.map((n, i) => (typeof n === 'object' ? (n.name || n.id || ('节点' + i)) : String(n)))
      const graphNodes = nodeNames.map(name => ({ name }))
      const links = []
      const idToName = {}

      nodes.forEach((n, i) => {
        // 允许节点是对象或纯字符串
        const name = typeof n === 'object' ? (n.name || n.id || ('节点' + i)) : String(n)
        // 记录 ID 映射关系，如果没传 ID 则默认用索引
        const nid = (typeof n === 'object' && n.id !== undefined) ? n.id : i;
        idToName[nid] = name
      })

      if (Array.isArray(latency)) {
        latency.forEach(link => {
          if (Array.isArray(link)) return
          // 这里的映射逻辑要涵盖 srcId/dstId 和 source/target 两种可能的写法
          const sourceName = idToName[link.srcId] || link.source || ('node_' + link.srcId)
          const targetName = idToName[link.dstId] || link.target || ('node_' + link.dstId)
          const val = link.delay !== undefined ? link.delay : link.value
          links.push({
            source: sourceName,
            target: targetName,
            value: val,
            lossRate: link.lossRate,
            availableBandWidth: link.availableBandWidth,
            lineStyle: { color: '#57befa', width: 2 }
          })
        })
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
      }, true) // <--- 关键点：设置为 true 代表不与旧数据合并，强制完全刷新
    },
    ql(){
      this.active = 0,
      this.computednode='',
      this.base64Image = ''
    },
    async attest() {
      // await sleep(1000);
      const fileInput = this.$refs.fileInput;
      if (fileInput.files.length === 0) {
        alert("请选择一个图像文件");
        return;
      }
      const imageFile = fileInput.files[0];
      this.fileSize = imageFile.size;
      const reader = new FileReader();
      reader.onload = async () => {
        // 图像文件的二进制数据
        const imageBinaryData = new Uint8Array(reader.result);
        this.imageBinaryData = imageBinaryData;
        
        // 注意：此处不再通过前端直连边缘节点（移除原来的 fetch 请求）
        // 调度与执行逻辑已统一移至 confirm() 方法中通过 Python 后端实现
        return;
      };

      // 读取图像文件为二进制数据
      reader.readAsArrayBuffer(imageFile);
      if (this.active <=5) this.active += 1;
      let data ={
          "a":this.a,
          "b":this.b,
          "c":this.c,
          "d":this.d
      }
      // 通过 Python 后端代理调用 Java /weight/
      getInferenceWeight(data).then(res => {
          console.log(res)
          this.one=res.a
          this.two=res.b
          this.three=res.c
          this.four=res.d
          this.valuefir=Math.floor((this.one*100))+'%'
          this.valuefir1=Math.floor((this.two*100))+'%'
          this.valuefir2=Math.floor((this.three*100))+'%'
          this.valuefir3=Math.floor((this.four*100))+'%'
        })
    },
    migrate(){
      axios
        .get('/deploy/list')
        .then((res) => {
          const payload = res.data ? res.data : [];
          // 兼容后端可能的返回结构：数组本身 / {data: []} / {list: []}
          let list = payload;
          // console.log(list);
          if (payload && !Array.isArray(payload) && Array.isArray(payload.data)) list = payload.data;
          if (payload && !Array.isArray(payload) && Array.isArray(payload.list)) list = payload.list;

          if (!Array.isArray(list)) list = [];

          // 归一化字段，确保模板里能正常展示
          const normalized = list.map((item) => {
            const obj = item || {};
            const rawTimestamp = obj.timestamp;
            let timestampText = '';
            if (rawTimestamp !== undefined && rawTimestamp !== null && rawTimestamp !== '') {
              const numericTs = Number(rawTimestamp);
              if (!Number.isNaN(numericTs)) {
                const ms = numericTs < 1e12 ? numericTs * 1000 : numericTs;
                const dt = new Date(ms);
                if (!Number.isNaN(dt.getTime())) {
                  const pad = (n) => String(n).padStart(2, '0');
                  timestampText = `${dt.getFullYear()}-${pad(dt.getMonth() + 1)}-${pad(dt.getDate())} ${pad(dt.getHours())}:${pad(dt.getMinutes())}:${pad(dt.getSeconds())}`;
                }
              }
            }
              // 格式化优化值显示：匹配后端新逻辑
              let displayParam = obj.relativeOptimizationParam ?? '';
              const strategy = obj.strategy || '';
              
              // 如果后端传过来的是纯数字（或数字字符串），我们按新逻辑格式化它
              if (displayParam !== '' && !isNaN(Number(displayParam))) {
                const val = Number(displayParam);
                if (strategy === '算力优先') {
                  const pct = Math.abs((val - 1.0) * 100).toFixed(1);
                  displayParam = `算力相对集群平均提升了${pct}%`;
                } else if (strategy) {
                  const pct = Math.abs((1.0 - val) * 100).toFixed(1);
                  const label = strategy.substring(0, 2);
                  displayParam = `${label}相对集群平均降低了${pct}%`;
                } else {
                  // 兜底逻辑
                  const pct = Math.abs((1.0 - val) * 100).toFixed(1);
                  displayParam = `指标相对优化${pct}%`;
                }
              }
              // 如果后端传的是已经格式化好的字符串，直接用即可

              // console.log(obj)

              return {
                ...obj,
                sourcenode: obj.sourceNode ?? '',
                destinationnode: obj.destinationNode ?? '',
                computenode: obj.nodeName ?? '',
                route: obj.transmissionPath ?? '',
                strategy: obj.strategy ?? '',
                relativeOptimizationParam: displayParam,
                timestampText
              };
            });

          // 1. 过滤“无需迁移”
          // 2. 按时间倒序排序（最新的在最上面）
          // 3. 只取最新的前 5 条
          this.card = normalized
            .filter((x) => x.route !== '无需迁移')
            .sort((a, b) => (b.timestamp || 0) - (a.timestamp || 0))
            .slice(0, 5);

          localStorage.setItem('migratecard', JSON.stringify(this.card));
        })
        .catch((err) => {
          console.error('deploy/list 获取调度记录失败：', err);
        });
    },
    auxiliary(){
      axios.post('/leadernode').then(res => {
        // console.log(res.data)
        this.auxiliaryData = res.data; // 将辅助数据保存在组件中
        this.processTableData(); // 处理表格数据
      })
    },
    getlist() {
      getSTK({})
        .then((res) => {
          this.tableData_t = res;
          return this.auxiliary(); // 返回这个 Promise
        })
        .then(() => {
          return getColony({}); // 返回另一个 Promise
        })
        .then((res) => {
          this.divisonResponse = res;
          this.groupData(); // 调用分类方法
        })
        .catch((error) => {
          console.error("An error occurred:", error);
        });
    },
    groupData() {
    // 确保两个请求都已完成
      if (Object.keys(this.tableData).length > 0 && Object.keys(this.divisonResponse).length > 0) {
        this.filteredData = {}; // 清空之前的分类数据
        // 遍历第一个请求返回的数组
        this.tableData.forEach(item => {
          const ip = item.ip;
          const value = this.divisonResponse[ip]; // 获取第二个响应中对应 IP 的值
          // 如果分类数据中已有相同值的数组，直接添加；否则新建一个数组
          if (this.filteredData[value]) {
            this.filteredData[value].push(item);
          } else {
            this.filteredData[value] = [item];
          }
        });
      }    
    },
    processTableData() {
      if (this.tableData_t && this.auxiliaryData) {
        this.tableData_t.forEach(item => {
          const name = item.name;
          // 判断 name 是否存在于辅助数据中
          const found = this.auxiliaryData.find(auxItem => auxItem === name);
          if (found) {
            item.type = "辅控节点";
          } else {
            item.type = "边缘节点";
          }
        });
      }
      this.tableData = this.tableData_t
      console.log(this.tableData)
    },
      // for (const key in this.filteredData) {
      //     if (this.filteredData.hasOwnProperty(key)) {
      //       this.filteredData[key].forEach((item, index) => {
      //         if (index === 0) {
      //           // 对每个数组内第一个字典添加字段 "type: 辅控节点"
      //           item.type = "辅控节点";
      //         } else {
      //           // 对其他字典添加字段 "type: 边缘节点"
      //           item.type = "边缘节点";
      //         }
      //       });
      //     }
      //   }
    g() {
      // console.log(this.value)
      // console.log(this.filteredData)
      // console.log(this.filteredData[selectedValue])
      const selectedValue = this.value; // 获取选择框当前选中的值
      this.tableData = this.filteredData[selectedValue] || []; // 根据选择的值显示对应的数据
    },
    ImageDetection(data) {
      return request({
      url: 'http://10.112.245.207:30094/api/stream/predict',
      method: 'post'
      })
    },
    handleRemove(file, fileList) {
        console.log(file, fileList);
    },
    handlePictureCardPreview(file) {
        this.dialogImageUrl = file.url;
        this.dialogVisible = true;
    },
    OpenTaskRequest() {
      this.TaskRequest = true
    },
    CloseTaskRequest() {
      this.TaskRequest = false
    },
    Openviewresult() {
      this.viewresult = true
    },
    Closeviewresult() {
      this.viewresult = false
    },
    handleRemove(file, fileList) {
      console.log(file, fileList);
    },
    handlePictureCardPreview(file) {
      this.dialogImageUrl = file.url;
      this.dialogVisible = true;
    },
    NewRequest() {
      let formData = new FormData();
      this.formData.forEach(file => {
          formData.append('pic', file.raw);
      })
      var that = this;
      // this.handleRequestAndResp(ImageDetection, {formData})
      ImageDetection(formData).then(res => {
          console.log("上传结果", res);
          this.imagedata = Array.isArray(res) ? res : []
          // this.$message({
          //     type: "msg",
          //     message: res.data.value,
          // });
      })
      this.CloseTaskRequest()
      this.elpercentage="40"
    },
    CalculateUninstallation() {
      this.elpercentage="70"
    },
    ViewResults() {
      this.elpercentage="100"
      this.background='2'
      this.Openviewresult()
    },
    // test(){
    //   let data ={
    //       "a":1,
    //       "b":1,
    //       "c":0,
    //       "d":0,
    //   }
    //   axios.post(    // this.test()'http://10.160.1.206:8081/weight/', data)
    //     .then(response => {
    //       // 请求成功时的处理
    //       console.log('POST请求成功', response.data);
    //     })
    //     .catch(error => {
    //       // 请求失败时的处理
    //       console.error('POST请求失败', error);
    //     });
    // },
    firsthandleChange(file,fileList) {
            // console.log(fileList);
            this.fileList = fileList;
        },
    handleRemove(file, fileList) {
        // console.log(file, fileList);
      },
    handlePictureCardPreview(file) {
      this.dialogImageUrl = file.url;
      this.dialogVisible = true;
    },
    updateValuefir3() {
      this.valuefir3 = (100 - (parseInt(this.valuefir) + parseInt(this.valuefir1) + parseInt(this.valuefir2)))+'%';
      if(parseInt(this.valuefir3)<0) this.valuefir3='0%'
    },
    postmess(){
      if (this.active <=5) this.active += 1;
      let data ={
          "a":String(this.a),
          "b":String(this.b),
          "c":String(this.c),
          "d":String(this.d)
      }
      // 通过 Python 后端代理调用 Java /weight/
      getInferenceWeight(data).then(res => {
          console.log(res)
          this.one=res.a
          this.two=res.b
          this.three=res.c
          this.four=res.d
          this.valuefir=(this.one*100)+'%'
          this.valuefir1=(this.two*100)+'%'
          this.valuefir2=(this.three*100)+'%'
          this.valuefir3=(this.four*100)+'%'
        })
    },
    confirm(){
      if (this.active <=2) this.active = 2;

      const fileInput = this.$refs.fileInput;
      if (!fileInput || fileInput.files.length === 0) {
        this.$message && this.$message.error ? this.$message.error('请先上传图片') : alert('请先上传图片')
        return
      }
      if (!this.targetNode) {
        this.$message && this.$message.error ? this.$message.error('请选择目标节点') : alert('请选择目标节点')
        return
      }

      // 构造 FormData
      const imageFile = fileInput.files[0];
      this.fileSize = imageFile.size;
      let formData = new FormData();
      formData.append('image', imageFile);
      formData.append('destination', this.targetNode);

      // 根据 Radio 选择设置 100% 权重
      formData.append('a', this.strategyRadio === '1' ? '1.0' : '0.0');
      formData.append('b', this.strategyRadio === '2' ? '1.0' : '0.0');
      formData.append('c', this.strategyRadio === '3' ? '1.0' : '0.0');
      formData.append('d', this.strategyRadio === '4' ? '1.0' : '0.0');
      formData.append('size', String(this.fileSize));
      formData.append('source', this.sourceNode);
      formData.append('destination', this.targetNode);

      console.log('Submitting to inference queue...')
      this.computednode = '排队中...'
      
      submitInferenceQueue(formData).then(res => {
          const taskId = res.taskId
          this.$message && this.$message.success ? this.$message.success('任务已进入后台队列，请稍候...') : console.log('Task queued:', taskId)
          // 开始轮询结果
          this.pollInferenceResult(taskId)
      }).catch(err => {
          console.error('提交队列失败', err)
          this.$message && this.$message.error ? this.$message.error('提交队列失败: ' + (err.message || err)) : alert('提交队列失败')
          this.computednode = '提交失败'
      })
    },
    pollInferenceResult(taskId) {
      queryInferenceQueueResult(taskId).then(res => {
        if (res.status === 'processing') {
          // 还在处理中，0.5秒后继续查
          setTimeout(() => {
            this.pollInferenceResult(taskId)
          }, 500)
        } else if (res.status === 'done') {
          // 处理完成
          this.computednode = res.nodeName || ''
          
          // 给后端异步写入留出 2.5s 缓冲，然后刷新右侧列表
          setTimeout(() => {
            this.migrate()
          }, 2500)

          // 确保内容看起来像 base64 且不包含提示报错的文本
          const isErrorText = res.result && (res.result.includes('error') || res.result.includes('Assertion'));
          
          if (res.result && !res.result.startsWith('data:image') && !isErrorText) {
            this.base64Image = 'data:image/jpeg;base64,' + res.result
          } else if (isErrorText) {
            this.base64Image = '' // 坏数据不显示
            this.$message.error('推理返回了异常文本，请检查后端算法服务')
          } else {
            this.base64Image = res.result || ''
          }
          this.$message && this.$message.success ? this.$message.success('推理任务执行完成！') : null
        } else if (res.status === 'error') {
          // 处理出错
          console.error('任务处理出错', res.detail)
          this.computednode = '推理出错'
          this.base64Image = '' // 出错时清除图片
          this.$message && this.$message.error ? this.$message.error('任务处理出错: ' + res.detail) : alert('任务处理出错')
        }
      }).catch(err => {
        console.error('查询结果失败', err)
      })
    },
    prev() {
      --this.active;
      if (this.active < 0) this.active = 0;
    },
    next(formName) {
      if (this.active <=5) this.active += 1;
    },
    resetForm(formName) {
      this.active = 0;
    },
    open() {
        this.$alert( '签订成功', {
          dangerouslyUseHTMLString: true
        });
      }
  }
}
</script>

<style lang="less" scoped>
  .custom-mark {
    position: absolute;
    top: 10px;
    transform: translateX(-50%);
    white-space: nowrap;
  }
  .custom-mark1 {
    position: absolute;
    top: 10px;
    transform: translateX(-50%);
    white-space: nowrap;
  }
  .custom-mark2 {
    position: absolute;
    top: 10px;
    transform: translateX(-50%);
    white-space: nowrap;
  }
  .custom-mark3 {
    position: absolute;
    top: 10px;
    transform: translateX(-50%);
    white-space: nowrap;
  }
  .custom-button {
  position: relative;
  bottom: -5px; /* 距离顶部的距离 */
  right: -56%;
}
.custom-button1 {
  position: relative;
  bottom: -5px; /* 距离顶部的距离 */
  right: -55%;
}
.scaled-image {
  // max-width: 355px; /* 设置最大宽度 */
  max-height: 285px; /* 设置最大高度 */
  width: auto; /* 宽度自动调整以保持比例 */
  height: auto; /* 高度自动调整以保持比例 */
}
</style> 
