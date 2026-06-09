<template>
  <div>
  <el-card class="boxUnder0">
      <div class="middle1" style="margin-top:7px;">
        <p style="margin-left: 3%;min-width: 25%;n" size="medium">命名空间：</p>      
        <el-select v-model="value01" 
          placeholder="请选择命名空间" 
          style="min-width: 45%;float: left;margin-left: 0.6%;"
          @change="handleValue01Change">
          <el-option
          v-for="item in options01"
          :key="item.value"
          :label="item.label"
          :value="item.value"
          style="width: 95%;" />
        </el-select>
        <el-button
        size="medium"
        type="primary"
        style="margin-left: 6%;"
        @click="queryClick11">重置</el-button>
      </div>
  </el-card><!-- 第一个卡片结束 -->
  <el-card class="boxUnder1">
    <div style="margin-top: 0.5%;width: 98%;margin-left: 1%;">
      <el-table :data="paginatedTableData" height="28vh" :row-style="{ height: '6.2vh' }">
        <el-table-column prop="name" label="名称" min-width="32%" align="center"></el-table-column>
        <el-table-column prop="replicas" label="副本数" min-width="28%" align="center"></el-table-column>
        <el-table-column prop="cpuUsage" label="cpu使用量(核)" min-width="42%" align="center"></el-table-column>
        <el-table-column prop="memoryUsage" label="内存使用量(字节)" min-width="39%" align="center"></el-table-column>
        <el-table-column prop="receiveRate" label="流量情况(字节 / 秒)" min-width="42%" align="center"></el-table-column>
        <el-table-column prop="creationTimestamp" label="创建时间" min-width="35%" align="center"></el-table-column>
        <!-- <el-table-column prop="age" label="运行时间" min-width="35%" align="center"></el-table-column> -->
        <el-table-column prop="nameSpace" label="命名空间" min-width="35%" align="center"></el-table-column>
        <el-table-column prop="operate" label="操作" min-width="85%">
          <template slot-scope="scope">
            <el-button size="mini" icon="el-icon-reading" type="warning" @click="OpenTelescopiccontrol(scope.row.name,scope.row.nameSpace)">伸缩配置</el-button>
            <el-button size="mini"  icon="el-icon-reading" type="primary" @click="goToContract(scope.row.name)">详情</el-button>
            <el-button size="mini"  icon="el-icon-reading" type="danger" @click="closeContract(scope.row.name)">关闭</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-dialog title="修改伸缩配置" :visible.sync="Telescopiccontrol" width="800px" :close-on-click-modal="false" style="padding:50px">
        <div slot="title" style="font-size: 24px">修改伸缩配置</div>
        <div style="margin-left: 25px;">
          <el-form>
            <el-row>
              <el-col :span="12">
                <el-form-item label="CPU权重:" class="custom-label">
                  <el-input
                    v-model="example"
                    style="margin-left: 0px; width: 200px;"
                    size="medium"
                    class="input"
                    placeholder="请输入CPU权重"
                    clearable
                  />
                </el-form-item>
                <!-- <el-form-item style="margin-top: -20px;">
                <div style="display: flex;font-size: 21.8px;">
                  <p>扩容属性设置：</p>
                </div>
                </el-form-item> -->
                <el-form-item label="扩容阈值:" class="custom-label" style="margin-top: 0px;">
                  <el-input
                    v-model="example1"
                    style="margin-left: 0px; width: 200px;"
                    size="medium"
                    class="input"
                    placeholder="请输入扩容阈值"
                    clearable
                  />
                </el-form-item>
                <el-form-item label="扩容步长:" class="custom-label" style="margin-top: 0px;">
                  <el-input
                    v-model="example2"
                    style="margin-left: 0px; width: 200px;"
                    size="medium"
                    class="input"
                    placeholder="请输入扩容步长"
                    clearable
                  />
                </el-form-item>
                <el-form-item label="最大副本数:" class="custom-label" style="margin-top: 0px;">
                  <el-input
                    v-model="example3"
                    style="margin-left: 0px; width: 200px;"
                    size="medium"
                    class="input"
                    placeholder="请输入副本数"
                    clearable
                  />
                </el-form-item>
                <!-- <el-form-item>
              <el-button type="primary" style="margin-left: 290px;">确 认</el-button> -->
              <!-- <el-button type="info" style="margin-left: 20px;" @click="CloseTelescopiccontrol">取 消</el-button> -->
            <!-- </el-form-item> -->
              </el-col>
              <el-col :span="12">
                <el-form-item label="内存权重:" class="custom-label">
                  <el-input
                    v-model="example4"
                    style="margin-left: 0px; width: 200px;"
                    size="medium"
                    class="input"
                    placeholder="请输入内存权重"
                    clearable
                  />
                </el-form-item>
                <!-- <el-form-item style="margin-top: -20px;">
                <div style="display: flex;font-size: 21.8px;">
                  <p>缩容属性设置：</p>
                </div>
                </el-form-item> -->
                <el-form-item label="缩容阈值:" class="custom-label" style="margin-top: 0px;">
                  <el-input
                    v-model="example5"
                    style="margin-left: 0px; width: 200px;"
                    size="medium"
                    class="input"
                    placeholder="请输入缩容阈值"
                    clearable
                  />
                </el-form-item>
                <el-form-item label="缩容步长:" class="custom-label" style="margin-top: 0px;">
                  <el-input
                    v-model="example6"
                    style="margin-left: 0px; width: 200px;"
                    size="medium"
                    class="input"
                    placeholder="请输入缩容步长"
                    clearable
                  />
                </el-form-item>
                <el-form-item label="最小副本数:" class="custom-label" style="margin-top: 0px;">
                  <el-input
                    v-model="example7"
                    style="margin-left: 0px; width: 200px;"
                    size="medium"
                    class="input"
                    placeholder="请输入副本数"
                    clearable
                  />
                </el-form-item>
                <!-- <el-form-item> -->
              <!-- <el-button type="primary" style="margin-left: 390px;">确 认</el-button>
              <el-button type="info" style="margin-left: 120px;" @click="CloseTelescopiccontrol">取 消</el-button> -->
            <!-- </el-form-item> -->、
                <!-- <el-button type="primary" style="margin-left: 150px;" @click="submitopen(scope.$index, scope.row)">确 认</el-button>
                <el-button type="info" style="margin-left: 20px;" @click="CloseTelescopiccontrol">取 消</el-button> -->
              </el-col>
            </el-row>
          </el-form>
            <el-button type="primary" style="margin-left: 450px;" @click="submitopen">确 认</el-button>
            <el-button type="info" style="margin-left: 20px;" @click="CloseTelescopiccontrol">取 消</el-button>
        </div>
      </el-dialog>
      <!-- <el-dialog
        title="扩缩容情况"
        :visible.sync="dialogVisible"
        width="30%">
        <span style="font-size: 24px;margin-left: 120px;">扩缩容已成功开启</span>
        <span slot="footer" class="dialog-footer">
          <el-button type="primary" @click="dialogVisible = false">确 定</el-button>
        </span>
      </el-dialog> -->
      <div class="page">
        <el-pagination
          :page-size="3" 
          :total="filteredTableData.length" 
          layout="prev, pager, next"
          @current-change="handlePageChange" 
        ></el-pagination>
      </div>
    </div>
  </el-card> <!-- 第二个卡片结束 -->
  <el-card class="boxUnder2">
    <!-- <div class="top" style="width: 100%;">
      <div @click="showEchart1" style="width: 10.5%;height: 80px;border: 1.5px solid rgb(220,220,220);margin-right: 4%;">
        <p style="font-size: 15px;margin-left: 6%;color: black;font-weight: bold;">运行状态</p>
        <div style="margin-left: 10%;">node-172</div>
      </div>
      <div @click="showEchart2" class="gradient-div" style="margin-right: 4%;">
          <i class="el-icon-s-tools" style="margin-top: 3%;margin-left: 3%;"></i>
          <span style="font-size: 15px;"> cpu使用率</span>
          <div style="font-size: 32px;margin-top: 3%;margin-left: 3%;">3.25%</div>
      </div>
      <div @click="showEchart3" class="gradient-div1" style="margin-right: 4%;">
          <i class="el-icon-goods" style="margin-top: 3%;margin-left: 3%;"></i>
          <span style="font-size: 15px;"> 内存使用率</span>
          <div style="font-size: 32px;margin-top: 3%;margin-left: 3%;">23.65%</div>
      </div>
      <div class="gradient-div2">
          <i class="el-icon-goods" style="margin-top: 3%;margin-left: 3%;"></i>
          <span style="font-size: 15px;"> GPU使用率</span>
          <div style="font-size: 32px;margin-top: 3%;margin-left: 3%;">53.65%</div>
      </div>
    </div> -->
    <div class="middle" style="width: 100%;margin-top: 0.8%;">
    <div class="myEcharts1" v-if="showChart === 'myEcharts1'" style="width:100%;">
      <div id="main" style="width: 115%;height: 42vh;margin-left: -6.5%;"></div>
    </div> <!-- 图形1 -->
    </div>    <!-- 所有echarts图形 -->
  </el-card>
  </div>
</template>

<script>
import {getDeployment} from '@/api/appManage'
import {getSVCcpu,getMem,postopen,getlist,closeConfiguration} from '@/api/expansionAndContraction'
export default {
  data() {
      return {
        opendata:[],
        namespaceArray:[],
        dialogVisible:false,
        namespace:'',
        getelectnamespace:[],
        arr:[],
        arr1:[],
        datamess:[],
        datamess1:[],
        datamess2:[],
        datamess3:[],
        datamess4:[],
        currentTime: null,
        selectedNamespace: '', // 用于保存当前选中的命名空间
        token:'',
        deployname:'',
        Telescopiccontrol:false,
        example:'',
        example1:'',
        example2:'',
        example3:'',
        example4:'',
        example5:'',
        example6:'',
        example7:'',
        echartsInstance1: null,
        echartsInstance2: null,
        echartsInstance3: null,
        valuebox:'3',
        showBox:'false',
        showChart: 'myEcharts1', // Initialize to show myEcharts1
        currentPage: 1, // 初始页码为1
        tableData: [],
        value01:'',
        options01: [],
      }
    },

  methods:{
    submitopen(){
      let data = {
        "namespace":this.namespace,
        "deployment_name":this.deployname,
        "weight_resources_map":{"C":Number(this.example),"M":Number(this.example4)},
        "threshold_scale":[Number(this.example1),Number(this.example5)],
        "step_scaling":[Number(this.example2),Number(this.example6)],
        "max_min_num":[Number(this.example3),Number(this.example7)]
      }
      postopen(data).then(res => {
        if(res == "扩缩容开启"){
          this.$message.success('扩缩容配置成功')
        }
      })
      this.CloseTelescopiccontrol()
    },
    updateCurrentHour() {
        const now = new Date();
        const hour = now.getHours();
        this.datamess = Array.from({ length: 12 }, (_, index) => {
          const hourValue = (hour - (index * 2)) % 24;
          const formattedHour = hourValue < 0 ? hourValue + 24 : hourValue;
          return formattedHour + ':00';
        }).reverse();
      },
    queryClick11(){
      this.value01='';
      this.selectedNamespace='';
      this.datamess1=this.datamess3;
      this.datamess2=this.datamess4;
      this.myEcharts1()
    },
    handleValue01Change() {
      this.selectedNamespace = this.value01; 
      this.currentPage=1;
      // 将选择的命名空间保存到selectedNamespace
    },
    closeContract(name){
      let data = {
        "deployment_name": name
      }
      closeConfiguration(data).then(res => {
        if(res == "扩缩容关闭"){
          this.$message.success('扩缩容关闭成功')
        }else{
          this.$message.error('扩缩容未开启')
        }
      })
    },
      goToContract(mess){
        let data={
          "svcName":mess,    
          "step":2
        }
        getSVCcpu(data).then(response => {
            // 请求成功时的处理
            // console.log(response[0].values)
            this.arr=response[0].values;
            this.datamess1 = this.arr.map(item => {
            const value = parseFloat(item[1]) * 1;
            return value;}).slice();
            while (this.datamess1.length < 12) {
              this.datamess1.unshift(0);
            }
            this.myEcharts1()
          })
          getMem(data).then(response => {
            // 请求成功时的处理
            // console.log(response[0].values)
            this.arr=response[0].values;
            this.datamess2 = this.arr.map(item => {
            const value = parseFloat(item[1]);
            return value;}).slice();
            while (this.datamess2.length < 12) {
              this.datamess2.unshift(0);
            }
            this.myEcharts1()
            })
      },
      OpenTelescopiccontrol(name,space) {
        this.deployname=name;
        this.namespace=space;
        // console.log(space)
        this.Telescopiccontrol = true
      },
      CloseTelescopiccontrol() {
        this.Telescopiccontrol = false,  
        this.example='',
        this.example1='',
        this.example2='',
        this.example3='',
        this.example4='',
        this.example5='',
        this.example6='',
        this.example7=''
      },
      closeBox(){
        this.showBox = false;
        this.valuebox= 3
        },
      alertinfo(){
        this.showBox = true;
      },
      incrementValue() {
        this.valuebox++;
      },
      decrementValue() {
        this.valuebox--;
      },
      showEchart1() {
        this.showChart = 'myEcharts1';
        this.$nextTick(() => {
        this.myEcharts1();
        });
      },
      handlePageChange(newPage) {
      this.currentPage = newPage;
    },
    myEcharts1() {
    var myChart = this.$echarts.init(document.getElementById('main'));
    // 指定图表的配置项和数据
    var option = {
      legend: {
        data: ['CPU使用量  ', '内存使用量'],
        textStyle: {
          color: 'rgb(72, 170, 218)'
        },
        // selectedMode: 'single', // 设置为'single'
        selected: {
          'CPU使用量  ': true, // 初始时不显示CPU使用率的数据点
          '内存使用量': true // 初始时不显示内存使用率的数据点
        },
        onClick: function(name) {
          var option = myChart.getOption();
          var selected = option.legend[0].selected;
          selected[name] = !selected[name];
          myChart.setOption(option);
        }
      },
      xAxis: {
        type: 'category',
        boundaryGap: false,
        data: this.datamess,
        axisLabel: {
          textStyle: {
            color: 'rgb(72, 170, 218)'
          }
        },
        axisLine: {
          lineStyle: {
            color: 'rgb(72, 170, 218)'
          }
        }
      },
      yAxis: [
        {
          type: 'value',
          splitNumber: 8,
          splitLine: {
            show: true
          },
          splitArea: {
            show: true,
            areaStyle: {
              color: ['rgb(255, 255, 255)', 'rgb(249, 249, 249)']
            }
          },
          axisLine: {
            show: true,
            lineStyle: {
              color: 'rgb(72, 170, 218)'
            }
          },
          axisLabel: {
            textStyle: {
              color: 'rgb(72, 170, 218)'
            },
            formatter: '{value}核'
          }
        },
        {
          type: 'value',
          splitNumber: 8,
          splitLine: {
            show: true
          },
          splitArea: {
            show: true,
            areaStyle: {
              color: ['rgb(255, 255, 255)', 'rgb(249, 249, 249)']
            }
          },
          axisLine: {
            show: true,
            lineStyle: {
              color: 'rgb(255, 0, 0)'
            }
          },
          axisLabel: {
            textStyle: {
              color: 'rgb(255, 0, 0)'
            },
            formatter: '{value}M'
          }
        }
      ],
      series: [
        {
          name: 'CPU使用量  ',
          data: this.datamess1,
          type: 'line',
          smooth: true,
          yAxisIndex: 0,
          symbol: 'none', // 修改为'circle'
          lineStyle: {
            color: 'rgb(68, 143, 250)',
          },
          itemStyle: {
            color: 'rgb(68, 143, 250)'
          },
          areaStyle: {
            normal: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgb(156, 202, 226)' },
                { offset: 1, color: 'rgb(255, 255, 255)' }
              ])
            }
          }
        },
        {
          name: '内存使用量',
          data: this.datamess2,
          type: 'line',
          smooth: true,
          yAxisIndex: 1,
          symbol: 'none', // 修改为'circle'
          lineStyle: {
            color: 'rgb(254, 170, 199)'
          },
          itemStyle: {
            color: 'rgb(254, 170, 199)'
          }
        }
      ],
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross'
        },
        formatter: function(params) {
          var result = '<strong>'+params[0].name+'</strong>' + '<br>';
          for (var i = 0; i < params.length; i++) {
            var seriesColor = params[i].color; // 获取系列的颜色
            result += '<div style="display:inline-block; width: 10px; height: 10px; background-color: ' + seriesColor + '; border-radius: 50%; margin-right: 5px;"></div>' + params[i].seriesName + ': <strong>' + params[i].value + '</strong><br>';
          }
          return result;
        }
      }
    };
    // 使用刚指定的配置项和数据显示图表。
    myChart.setOption(option);
    },
    getdeploy(){
      getDeployment().then(response => {
            // this.tableData=response
            this.getelectnamespace=response
            this.namespaceArray = this.getelectnamespace.map(item => item.nameSpace);
            // console.log(this.namespaceArray);
            this.namespaceArray = [...new Set(this.namespaceArray)];
            for (var i = 0; i < this.namespaceArray.length; i++) {
              var value = this.namespaceArray[i];
              var label = this.namespaceArray[i];
              var option = {
                value: value,
                label: label
              };
              this.options01.push(option);
            }
            for(var i = 0; i < this.namespaceArray.length; i++){
              let data = {
                "namespace":this.namespaceArray[i]
              }
              let name = this.namespaceArray[i]
              getlist(data).then(res=>{
                for(var y = 0;y<res.length;y++){
                  var keyToAdd = 'nameSpace';
                  var valueToAdd = name;
                  for (var z = 0; z < res.length; z++) {
                  // 使用对象的键值对语法来为每个对象添加键值对
                  res[z][keyToAdd] = valueToAdd;
                  console.log(res[z].cpuUsage)
                  res[z].cpuUsage=parseFloat(res[z].cpuUsage).toFixed(5);
                }
                  this.tableData.push(res[y])
                  // console.log(this.tableData)
                }
              })
            }
          })
      },
      getopendata(){
        getDeployment().then(response => {
            let newdata=response
            this.opendata = newdata.map(item => item.name);
            // console.log(this.opendata);
            for(var i =0;i<this.opendata.length;i++){
              if(this.opendata[i]!=='coredns'&&this.opendata[i]!=='kube-state-metrics'&&this.opendata[i]!=='metrics-server'&&this.opendata[i]!=='cloudcore'){
                this.goToContract('coredns')
                let data={
                  "svcName":'coredns',
                  "step":2
                }
                getSVCcpu(data).then(response => {
                    // 请求成功时的处理
                    // console.log(response[0].values)
                    this.arr=response[0].values;
                    this.datamess3 = this.arr.map(item => {
                    const value = parseFloat(item[1]) * 1;
                    return value;}).slice();
                  })
                  getMem(data).then(response => {
                    // 请求成功时的处理
                    // console.log(response[0].values)
                    this.arr=response[0].values;
                    this.datamess4 = this.arr.map(item => {
                    const value = parseFloat(item[1]);
                    return value;}).slice();
                    })
                break
              }
            }
          })
      },
  },
  created() {
    this.updateCurrentHour(); // 初始化时获取当前整点时间
    setInterval(this.updateCurrentHour, 3600000); // 每小时更新一次整点时间
  },
  computed: {
    filteredTableData() {
      if (!this.selectedNamespace) {
        // 如果没有选择命名空间，返回所有数据
        return this.tableData;
      } else {
        // 如果选择了命名空间，只返回匹配命名空间的数据
        return this.tableData.filter(item => item.nameSpace === this.selectedNamespace);
      }
    },
    paginatedTableData() {
      const startIndex = (this.currentPage - 1) * 3; // 计算起始索引
      const endIndex = startIndex + 3; // 计算结束索引
      return this.filteredTableData.slice(startIndex, endIndex);
    },
  },
  mounted() {
    this.getopendata();
    this.getdeploy();
    window.addEventListener('resize', () => {
    // 在这里执行窗口大小改变时的操作
     this.$echarts.getInstanceByDom(document.getElementById('main')).resize();
  });
    // console.log('组件已挂载'); 
    this.closeBox ();
  	this.myEcharts1();
  }
};
</script>

<style lang="less" scoped>
.el-dialog .el-dialog__header,
.boxTitle {
  background-color: rgb(230, 230, 230);
  height: 5vh;
  justify-content: center; /* 水平居中 */
  align-items: center; /* 垂直居中 */
}
.boxUnder0{
  background-color: white;
  width: 98%;
  height: 100px;
  margin-top: 1%;
  margin-left: 1%;
  display: flex;
}
.boxUnder1{
  background-color: white;
  width: 98%;
  height: 36vh;
  margin-top: 1.5%;
  margin-left: 1%;
}
.boxUnder2{
  background-color: white;
  width: 98%;
  height: 43.6vh;
  margin-top: 1.5%;
  margin-left: 1%;
}
.boxTitle{
  background-color: rgb(248, 248, 248);
  width: 100%;
  height: 60px;
  border-radius: 16px 16px 0px 0px;
  border-bottom: 1px solid rgba(207, 207, 207, 0.445);
}
.top{
  margin-top: 1%;
  margin-left: 2%;
  margin-right: 3%;
  width: 95%;
  display: flex; /* 使用 Flexbox 布局 */
  align-items: center; /* 垂直居中 */
}
.myEcharts1{
  margin-left: 0%;
}
.middle1{
  display: flex;
  align-items: center;
}
.middle{
  width: 100%;
}
.page{
  margin-left: 80%;
  margin-top: 0.5%;
}
.gradient-div {
    width: 10.5%;
    height: 80px;
    background: linear-gradient(to right, rgb(204,255,241), rgb(112,233,244));
    /* 渐变方向：从左到右 */
    /* 渐变起始颜色：红色 (#ff0000) */
    /* 渐变结束颜色：绿色 (#00ff00) */
  }
  .gradient-div1 {
    width: 10.5%;
    height: 80px;
    background: linear-gradient(to right, rgb(203,251,255), rgb(135,215,255));
    /* 渐变方向：从左到右 */
    /* 渐变起始颜色：红色 (#ff0000) */
    /* 渐变结束颜色：绿色 (#00ff00) */
  }
  .gradient-div2 {
    width: 10.5%;
    height: 80px;
    background: linear-gradient(to right, rgb(190,228,255), rgb(146,182,255));
    /* 渐变方向：从左到右 */
    /* 渐变起始颜色：红色 (#ff0000) */
    /* 渐变结束颜色：绿色 (#00ff00) */
  }
  .info-box{
    z-index: 1000; /* 调整z-index值以适应你的页面 */
    position: absolute;
    width: 460px;
    height: 200px;
    margin-left: 36%;
    margin-top: 16%;
    display: flex;
    border: 1px solid rgb(200, 200, 200); /* 添加1像素宽度的黑色边框 */
    background-color: rgb(255,255,255);
    align-items: center; /* 居中元素 */
  }
  .close-button {
  position: absolute;
  top: 10px;
  right: 10px;
  /* 其他样式属性，以便按钮位于右上角 */
}
.close-button01{
  position: absolute;
  bottom: 20px;
  right: 20px;
}
/deep/.custom-label label {
  font-size: 16px; /* 设置您想要的字体大小 */
  text-align: right; /* 将 label 右对齐 */
  width: 120px; /* 可以根据需要设置 label 的宽度 */
}
</style>