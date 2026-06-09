<template>
  <el-card class="container">
    <el-steps :active="active" align-center finish-status="success" style="margin-bottom: 40px;margin-top: 60px;">
      <!-- <el-step title="集群总览" icon="el-icon-edit"></el-step> -->
      <el-step title="策略选择" icon="el-icon-edit"></el-step>
      <el-step title="权重选择" icon="el-icon-edit"></el-step>
      <el-step title="任务结果" icon="el-icon-upload"></el-step>
    </el-steps>
    <!-- <div class="step-one" v-show="active == 0">
      <div>
          <div style="float:left;width:66%;height:820px;margin-left: 0.5%;margin-right: 1%;">
            <el-card style="width:100%;height:360px;">
              <p style="width: 100%; margin-top: 10px;margin-bottom: 20px;margin-left: 5px;float:left;z-index: 1;" size="medium"><b>卫星节点列表</b></p>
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
              <el-table-column
                prop="经度"
                label="经度">
              </el-table-column>
              <el-table-column
                prop="维度"
                label="纬度">
              </el-table-column>
              <el-table-column
                prop="高度"
                label="高度">
              </el-table-column>
            </el-table>
            </el-card>
            <el-card style="width:100%;height:600px;margin-top: 20px;">
              <p style="width: 200px; margin-top: 10px;margin-bottom: 20px;margin-left: 5px;float:left;z-index: 1;" size="medium"><b>计算任务管理概览</b></p>
              <img src="@/assets/Calculateuninstallation/background.png" alt="" style="width: 80%;max-height: 600px;margin-left: 8%;">
            </el-card>
          </div>
          <el-card style="width:32%;height:980px;">
            <p style="width: 200px; margin-left: 5px;float:left;margin-bottom: 20px;" size="medium"><b>调度记录</b></p>       
            <el-card v-for="o in card" :key="o.id || o.timestamp || o.nodeName || o.destinationnode" style="width:100%;margin-bottom: 40px;margin-top: 40px;">
              <div style="margin-left: 30px;">
                <p>源节点：<span>{{ o.sourcenode || '' }}</span></p>
                <p>目的节点：<span>{{ o.destinationnode || '' }}</span></p>
                <p>迁移路径：<span>{{ o.route || '' }}</span></p>
                <p>策略：<span>{{ o.strategy || '' }}</span></p>
                <p>优化值：<span>{{ o.relativeOptimizationParam || '' }}</span></p>
                <p>时间：<span>{{ o.timestampText || '' }}</span></p>
              </div>
            </el-card>
          </el-card>
      <el-button type="success" @click="active+=1" v-if="active == 0" style="margin-top: 24px;margin-left: 79%;">下一步，策略选择</el-button> 
      </div>
    </div> -->
    <div class="step-two" v-show="active == 0" style="margin-bottom: 26px;">
      <el-card style="width:70%;height:480px;margin:auto;justify-content: center;">
        <p style="width: 200px; margin-left: 10px;float:left;font-size: 22px;margin-top: 10px;"><b>策略选择</b></p>
        <hr style="width: 100%;margin-top: 60px;background-color: #a3a1a1;">
        <el-form>
            <el-form-item style="margin-left: 25%;margin-top: 3%;">
              <div style="display: flex;align-items: center;">
              <p style="font-size: 21px;width: 180px;"><b>◉ 上传计算任务:</b></p>
              <input type="file" ref="fileInput" style="font-size: 16.6px;margin-left: 0.2%;">
            </div>
            </el-form-item>
        </el-form>
        <p style="margin-top: 0%;margin-bottom: 2%;margin-left: 25%;font-size: 21px;"><b>◉ 策略详细配置：</b></p>
        <div style="margin-left: 26%;">
          <div style="display: flex; align-items: center;">
            <el-checkbox v-model="checked1" style="display: flex; align-items: center;">
              <p style="width: 200px; margin-left: 10px; float: left; font-size: 18px;" size="small">
                <b>时延优先调度策略</b>
              </p>
            </el-checkbox>
            <el-checkbox v-model="checked2" style="display: flex; align-items: center;">
              <p style="width: 200px; margin-left: 10px; float: left; font-size: 18px;" size="small">
                <b>算力优先调度策略</b>
              </p>
            </el-checkbox>
          </div>
          <div style="display: flex; align-items: center;">
            <el-checkbox v-model="checked3" style="display: flex; align-items: center;">
              <p style="width: 200px; margin-left: 10px; float: left; font-size: 18px;" size="small">
                <b>能耗优先调度策略</b>
              </p>
            </el-checkbox>
            <el-checkbox v-model="checked4" style="display: flex; align-items: center;">
              <p style="width: 200px; margin-left: 10px; float: left; font-size: 18px;" size="small">
                <b>负载优先调度策略</b>
              </p>
            </el-checkbox>
          </div>
        </div>
        <hr style="width: 100%;margin-top: 39px;background-color: #a3a1a1;">
        <!-- <el-button type="primary" @click="prev" v-if="active == 1" class="custom-button1">上一步</el-button> -->
        <el-button type="success" @click="attest" v-if="active == 0" class="custom-button">下一步，权重选择</el-button> 
      </el-card>
    </div>
    <div class="step-two" v-show="active == 1" style="margin-bottom: 26px;">
      <el-card style="width:60%;height:650px;margin:auto;">
        <p style="width: 200px; margin-left: 10px;float:left;font-size: 21px;" size="large"><b>权重选择</b></p>
        <hr style="width: 100%;margin-top: 60px;background-color: #a3a1a1;">
        <div>
          <p style="font-size: 20px;margin-left: 1%;"><b>时延优先调度策略</b></p>
          <div style="display: flex;margin-left: 1%;align-items: center;">
            <vue-slider v-model="valuefir" :marks="false"  :data="data" style="width: 70%;"
            :process-style="{ backgroundColor: 'rgb(76, 167, 222)' }" :tooltip-style="{ backgroundColor: 'rgb(76, 167, 222)', borderColor: 'rgb(76, 167, 222)' }" 
            :dot-style="{ backgroundColor: 'rgb(76, 167, 222)', borderColor: 'rgb(76, 167, 222)' }">
            </vue-slider>
            <p style="margin-left: 5%;width: 10;font-size: 20px;"><b>策略占比：</b></p> <el-input v-model="valuefir" style="width: 9%;"></el-input>
          </div>
          <p style="font-size: 20px;margin-left: 1%;margin-top: 1%;"><b>算力优先调度策略</b></p>
          <div style="display: flex;margin-left: 1%;align-items: center;">
            <vue-slider v-model="valuefir1" :marks="false" :data="data" style="width: 70%;" 
            :process-style="{ backgroundColor: 'rgb(108, 195, 41)' }" :tooltip-style="{ backgroundColor: 'rgb(108, 195, 41)', borderColor: 'rgb(108, 195, 41)' }" 
            :dot-style="{ backgroundColor: 'rgb(108, 195, 41)', borderColor: 'rgb(108, 195, 41)' }">
            </vue-slider>
            <p style="margin-left: 5%;width: 10;font-size: 20px;"><b>策略占比：</b></p> <el-input v-model="valuefir1" style="width: 9%;"></el-input>
          </div>
          <p style="font-size: 20px;margin-left: 1%;margin-top: 1%;"><b>能耗优先调度策略</b></p>
          <div style="display: flex;margin-left: 1%;align-items: center;">
            <vue-slider v-model="valuefir2" :marks="false" :data="data" style="width: 70%;"
            :process-style="{ backgroundColor: 'rgb(238,102,102)' }" :tooltip-style="{ backgroundColor: 'rgb(238,102,102)', borderColor: 'rgb(238,102,102)' }" 
            :dot-style="{ backgroundColor: 'rgb(238,102,102)', borderColor: 'rgb(238,102,102)' }">
            </vue-slider>
            <p style="margin-left: 5%;width: 10;font-size: 20px;"><b>策略占比：</b></p> <el-input v-model="valuefir2" style="width: 9%;"></el-input>
          </div>
          <p style="font-size: 20px;margin-left: 1%;margin-top: 1%;"><b>负载优先调度策略</b></p>
          <div style="display: flex;margin-left: 1%;align-items: center;">
            <vue-slider v-model="valuefir3" :marks="false" :data="data" style="width: 70%;"
            :process-style="{ backgroundColor: 'rgb(128, 216, 207)' }" :tooltip-style="{ backgroundColor: 'rgb(128, 216, 207)', borderColor: 'rgb(128, 216, 207)' }" 
            :dot-style="{ backgroundColor: 'rgb(128, 216, 207)', borderColor: 'rgb(128, 216, 207)' }">
            </vue-slider>
            <p style="margin-left: 5%;width: 10;font-size: 20px;"><b>策略占比：</b></p> 
            <el-input v-model="valuefir3" style="width: 9%;"></el-input>
          </div>
        </div>
        <hr style="width: 100%;margin-top: 30px;background-color: #a3a1a1;">
        <el-button type="primary" @click="prev" v-if="active == 1" class="custom-button1">上一步</el-button>
        <el-button type="success" @click="confirm" v-if="active == 1" class="custom-button">下一步，任务结果</el-button>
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
        <!-- <el-button type="primary" @click="prev" v-if="active == 3" style="margin-top: 10px;margin-left: 75%;">上一步</el-button> -->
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
import { getSTK, getColony, getInferenceWeight, dispatchInference } from '@/api/computeManage'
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
      card1:[{
        sourcenode: 'node5',
        destinationnode:'node2',
        route :'node5->node2->node3'
      },{
        sourcenode: 'node2',
        destinationnode:'node4',
        route :'node2->node6->node4'
      },{
        sourcenode: 'node2',
        destinationnode:'node4',
        route :'node2->node6->node4'
      },{
        sourcenode: 'node2',
        destinationnode:'node4',
        route :'node2->node6->node4'
      }],
      computednode:'',
      one:'',
      two:'',
      three:'',
      four:'',
      fileList: [],
      task1:'',
      task2:'',
      task3:'',
      task4:'',
      data:[],
      valuefir:'',
      valuefir1:'',
      valuefir2:'',
      valuefir3:'',
      active: 0,
      labelPosition: 'top',
      radio: '1',
      checked1: false,
      checked2: false,
      checked3: false,
      checked4: false,
      checked5: false,
      checked6: false,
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
      dialogImageUrl: '',
      dialogVisible: false,
      tableData_t:[],
      tableData: [{
            name: 'node1',
            type: '辅控节点',
            ip: '192.168.23.75',
            longitude: '116.4',
            latitude: '39.9',
            height:'791.281044'
          }, {
            name: 'node2',
            type: '边缘节点',
            ip: '192.168.23.76',
            longitude: '118.4',
            latitude: '40.9',
            height:'783.925876'
          }, {
            name: 'node3',
            type: '边缘节点',
            ip: '192.168.23.77',
            longitude: '118.4',
            latitude: '38.9',
            height:'772.054581'
          }],
      
    }
  },
  created() { 
    this.getlist()
    const hasExecuted = sessionStorage.getItem('hasExecuted');
    if (hasExecuted!== 'true') {
      this.migrate();
      sessionStorage.setItem('hasExecuted', true);
    }else{
      this.card = JSON.parse(localStorage.getItem('migratecard')) || [];
    }
  },
  watch: {
    // 监听前三个进度条的变化
    valuefir: function(newVal) {
      this.updateValuefir3();
    },
    valuefir1: function(newVal) {
      this.updateValuefir3();
    },
    valuefir2: function(newVal) {
      this.updateValuefir3();
    },
  },
  computed:{
    a() {
      return this.checked1 ? 1 : 0;
    },
    b() {
      return this.checked2 ? 1 : 0;
    },
    c() {
      return this.checked3 ? 1 : 0;
    },
    d() {
      return this.checked4 ? 1 : 0;
    },
  },
  mounted() { 
    setInterval(() => {
      this.migrate();
    }, 10 * 60 * 1000); // 每10分钟执行一次
    for (var i = 0; i <= 100; i++) {
      this.data.push(i.toString()+'%');
    }
  },
  methods: {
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
        // 不在上传时直接调用 AI；调度与执行在“确认/执行”时触发
        return;
        try {
          // 发送POST请求，上传图像二进制数据
          const response = await fetch('http://10.112.245.207:30094/api/stream/predict', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/octet-stream', // 指定请求体的数据类型为二进制流
            },
            body: imageBinaryData, // 图像文件的二进制数据
          });

          if (!response.ok) {
            throw new Error('上传失败');
          }

          const data = await response.json();
          // console.log('上传成功:', data.value);
          this.base64Image01 = data.value
        } catch (error) {
          // console.error('上传失败:', error);
        }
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
            return {
              ...obj,
              sourcenode: obj.sourceNode ?? '',
              destinationnode: obj.destinationNode ?? '',
              computenode: obj.nodeName ?? '',
              route: obj.transmissionPath ?? '',
              strategy: obj.strategy ?? '',
              relativeOptimizationParam: obj.relativeOptimizationParam ?? '',
              timestampText
            };
          });

          // 过滤“无需迁移”的记录（若返回里存在该语义）
          this.card = normalized.filter((x) => x.route !== '无需迁移');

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
      if (this.active <=5) this.active += 1;
      // if((100 - parseInt(this.valuefir) - parseInt(this.valuefir1) - parseInt (this.valuefir2)- parseInt (this.valuefir3))<=0) alert("策略占比总和应为100%！！！")
      if(parseInt (this.valuefir3)<0) alert("每个策略占比都应大于等于0！！！")
      if((100 - parseInt(this.valuefir) - parseInt(this.valuefir1) - parseInt (this.valuefir2)- parseInt (this.valuefir3))!==0) alert("策略占比总和应为100%！！！")
      // 构造 FormData，通过 Python 后端完成调度 + 推理
      const fileInput = this.$refs.fileInput;
      const imageFile = fileInput.files[0];
      let formData = new FormData();
      formData.append('image', imageFile);
      formData.append('a', (parseInt(this.valuefir)/100).toString());
      formData.append('b', (parseInt(this.valuefir1)/100).toString());
      formData.append('c', (parseInt(this.valuefir2)/100).toString());
      formData.append('d', (parseInt(this.valuefir3)/100).toString());
      formData.append('size', String(this.fileSize));

      console.log('dispatching inference via Python backend...')
      dispatchInference(formData).then(res => {
          this.computednode = res.nodeName || ''
          // 确保 base64 字符串带有 Data URL 前缀
          if (res.result && !res.result.startsWith('data:image')) {
            this.base64Image = 'data:image/jpeg;base64,' + res.result
          } else {
            this.base64Image = res.result || ''
          }
        }).catch(err => {
          console.error('推理调度失败', err)
          this.$message && this.$message.error ? this.$message.error('推理调度失败: ' + (err.message || err)) : alert('推理调度失败')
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
