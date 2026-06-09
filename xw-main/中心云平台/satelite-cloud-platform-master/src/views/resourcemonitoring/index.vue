<template>
  <el-card class="outer">
    <div class="float_1">
      <div class="float2">
        <p class="tit">命名空间</p>
        <p class="num2">{{namespace}}</p>
      </div>
      <div class="float3">
        <p class="tit_container">容器名称</p>
        <p class="num2">{{name}}</p>
      </div>
    </div>
      <div class="float_11">
        <div class="float2">
          <p class="tit">所属节点</p>
          <p class="num2">{{node}}</p>
        </div>
        <div class="float3">
          <p class="tit">状态</p>
          <p class="num2">{{status}}</p>
        </div>
      </div>
      <div class="float">
        <p class="tit_2">CPU使用率</p>
        <div id="myChart" style="width:120%;height:270px;float:left;margin-left: -10%; margin-top: -18%;" />
      </div>
      <div class="float">
        <p class="tit_2">内存使用率</p>
        <div id="myChart2" style="width:120%;height:270px;float:left;margin-left:-10%; margin-top: -18%;" />
      </div>
      <div class="float_2">
        <div class="float2_2">
          <p class="tit_3">创建时间</p>
          <p class="num2_2">{{ creationTimestamp}}</p>
        </div>
        <div class="float3_2">
          <p class="tit_3">运行时间</p>
          <p class="num2_2">{{runningTime}}</p>
        </div>
      </div>
    <div class="floatSecond">
      <p class="tit2">CPU使用率/内存使用量</p>
      <div id="myChart4" style="width:95%;height:400px;float:left;margin-left: 2%" />
    </div>
    <div class="floatSecond">
      <p class="tit2">发送速率/接收速率</p>
      <div id="myChart5" style="width:95%;height:400px;float:left;margin-left: 2%" />
    </div>
  </el-card>
</template>

<script>
import {getCPUratio, getMemRatio, getReceiveRate, getTransmitRate, getCPUusage, getMemoryUsage, getOne} from '@/api/resourceMonitor'
export default {
  name: 'DispatchSituation',
  components: {},
  data() {
    return {
      namespace: '',
      name: '',
      node:'',
      status:'',
      creationTimestamp: '',
      runningTime: '',
      currentHour: null,
      timeArray:[],
      myData: '',
      myChart: '',
      opinionData: [
        { value: 18.19 }
      ],
      myChart2: '',
      opinionData2: [
        { value: 66 }
      ],
      myChart3: '',
      opinionData3: [
        { value: 80 }
      ],
      myChart4: '',
      myChart5: '',
      opinionData4:[],
      opinionData5:[],
      opinionData6:[],
      opinionData7:[]
    }
  },
  created() {
    this.updateCurrentHour(); // 初始化时获取当前整点时间
    setInterval(this.updateCurrentHour, 3600000); // 每小时更新一次整点时间
 },
  mounted: function(){ 
    this.getOneUp()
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
  methods: {
    getOneUp() {
      if(!this.$route.query.namespace){
        let params = {
        "namespace": "kube-system",
        "page":1,
        "number":10
      }
      getOne(params).then( res=> {
        this.namespace = res[0].namespcae
        this.name = res[0].name
        this.node = res[0].node
        this.status = res[0].status
        this.creationTimestamp = res[0].creationTimestamp
        this.runningTime = res[0].runningTime
        this.$nextTick(() => {
          this.drawChart()
          this.drawChart2()
          this.getCPUusageUp()
          this.getMemoryUsageUp()
        })
      })
      }else{
        this.namespace = this.$route.query.namespace
        this.name = this.$route.query.name
        this.node = this.$route.query.node
        this.status = this.$route.query.status
        this.creationTimestamp = this.$route.query.creationTimestamp
        this.runningTime = this.$route.query.runningTime
        this.$nextTick(() => {
          this.drawChart()
          this.drawChart2()
          this.getCPUusageUp()
          this.getMemoryUsageUp()
        })
      }
    },
    updateCurrentHour() {
      const now = new Date();
      const hour = now.getHours();
      this.timeArray = Array.from({ length: 12 }, (_, index) => {
        const hourValue = (hour - (index * 2)) % 24;
        const formattedHour = hourValue < 0 ? hourValue + 24 : hourValue;
        return formattedHour + ':00';
      }).reverse();
    },
    drawChart() {
      this.updateCurrentHour()
      this.getCPUratioUp()
    },
    drawChart2() {
      this.updateCurrentHour()
      this.getReceiveRateUp()
    },
    //api
    getCPUratioUp() {
      let data = {
        "containerName" : this.name,
        "step": 2
      }
      getCPUratio(data).then( res=>{
        for(let i=0; i<res[0].values.length; i++){
          this.opinionData4[i] = Number(res[0].values[i][1]).toFixed(2)
        }
        while (this.opinionData4.length < 12) {
          this.opinionData4.unshift(0);
        }
        this.$nextTick(() => {
          this.getMemRatioUp()
        })
      })
    },
    getMemRatioUp() {
      let data = {
        "containerName" : this.name,
        "step": 2
      }
      getMemRatio(data).then( res=>{
        for(let i=0; i<res[0].values.length; i++){
          this.opinionData5[i] = Number(res[0].values[i][1]).toFixed(2)
        }
        while (this.opinionData5.length < 12) {
          this.opinionData5.unshift(0);
        }
        this.$nextTick(() => {
          this.drawLine4()
        })
      })
    },
    getReceiveRateUp() {
      let data = {
        "containerName" : this.name,
        "step": 2
      }
      getReceiveRate(data).then( res=>{
        for(let i=0; i<res[0].values.length; i++){
          this.opinionData6[i] = Number(res[0].values[i][1]).toFixed(3) 
        }
        while (this.opinionData6.length < 12) {
          this.opinionData6.unshift(0);
        }
        this.$nextTick(() => {
          this.getTransmitRateUp()
        })
      })
    },
    getTransmitRateUp() {
      let data = {
        "containerName" : this.name,
        "step": 2
      }
      getTransmitRate(data).then( res=>{
        for(let i=0; i<res[0].values.length; i++){
          this.opinionData7[i] = Number(res[0].values[i][1]).toFixed(3) 
        }
        while (this.opinionData7.length < 12) {
          this.opinionData7.unshift(0);
        }
        this.$nextTick(() => {
          this.drawLine5()
        })
      })
    },
    getCPUusageUp() {
      let data = {
        "containerName" : this.name
      }
      getCPUusage(data).then( res=>{
        this.opinionData[0].value = Number(res.value[1]).toFixed(2)
        this.$nextTick(() => {
          this.drawLine()
        })
      })
    },
    getMemoryUsageUp() {
      let data = {
        "containerName" : this.name
      }
      getMemoryUsage(data).then( res=>{
        this.opinionData2[0].value = Number(res.value[1]).toFixed(2)
        this.$nextTick(() => {
          this.drawLine2()
        })
      })
    },
    drawLine() {
      this.myChart = this.$echarts.init(document.getElementById('myChart'))
      this.myChart.setOption({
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
              length: 27,
              lineStyle: {
                color: '#fff',
                width: 4
              }
            },
            axisLabel: {
              color: 'inherit',
              distance: 40,
              fontSize: 10
            },
            detail: {
              valueAnimation: true,
              formatter: '{value} %',
              fontSize: '25px',
              color: 'inherit'
            },
            data: this.opinionData
          }
        ]
      })
    },
    drawLine2() {
      this.myChart2 = this.$echarts.init(document.getElementById('myChart2'))
      this.myChart2.setOption({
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
              length: 27,
              lineStyle: {
                color: '#fff',
                width: 4
              }
            },
            axisLabel: {
              color: 'inherit',
              distance: 40,
              fontSize: 10
            },
            detail: {
              valueAnimation: true,
              formatter: '{value} %',
              fontSize: '25px',
              color: 'inherit'
            },
            data: this.opinionData2
          }
        ]
      })
    },
    drawLine3() {
      this.myChart3 = this.$echarts.init(document.getElementById('myChart3'))
      this.myChart3.setOption({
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
              length: 27,
              lineStyle: {
                color: '#fff',
                width: 4
              }
            },
            axisLabel: {
              color: 'inherit',
              distance: 40,
              fontSize: 10
            },
            detail: {
              valueAnimation: true,
              formatter: '{value} %',
              color: 'inherit'
            },
            data: this.opinionData3
          }
        ]
      })
    },
    drawLine4() {
      let max = (Math.max(...this.opinionData4))*2
      let max2 = (Math.max(...this.opinionData5))*1.2
      this.myChart4 = this.$echarts.init(document.getElementById('myChart4'))
      this.myChart4.setOption({
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'cross',
            label: {
              backgroundColor: '#6a7985'
            }
          }
        },
        legend: {
          data: ['CPU使用率', '内存使用量']
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: [{
          type: 'category',
          boundaryGap: false,
          data: this.timeArray
        }],
        yAxis: [{
          min: 0,
          max: max,
          type: 'value',
          name: 'CPU使用率',
          position: 'left',
          alignTicks: true,
          axisLine: {
            show: false,
          },
          axisLabel: {
            formatter: function (value, index) { // y轴显示
              return value.toFixed(2) + '%';
            }
          }
        },{
          min: 0,
          max: max2,
          type: 'value',
          name: '内存使用量',
          position: 'right',
          alignTicks: true,
          axisLine: {
            show: false,
          },
          axisLabel: {
            formatter: function (value, index) {
              return value.toFixed(2) + 'MB';
            }
          }
        }],
        series: [{
          name: 'CPU使用率',
          type: 'line',
          yAxisIndex: 0, // 与第一个y轴对应
          itemStyle : {  
	          normal : {  
	            color:'rgba(18, 149, 236, 0.8)',  
	            lineStyle: {
                color: 'rgba(18, 149, 236, 0.5)'
              }, 
            }  
	        },  
          areaStyle: { // 面积填充渐变色
            normal: {
            color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(18, 149, 236, 0.3)' }, 
              { offset: 1, color: 'rgba(18, 149, 236, 0)' } 
            ])
          }
          },
          emphasis: {
            focus: 'series'
          },
          data:this.opinionData4 , // test:[41682,420864,424778,428735,432390,436125,443171,393314,381566]
        },
        {
          name: '内存使用量',
          type: 'line',
          yAxisIndex: 1,
          itemStyle : {  
	          normal : {  
	            color:'rgba(105, 194, 65, 0.8)',  
	            lineStyle: {
                color: 'rgba(105, 194, 65, 0.5)'
              }, 
            }  
	        }, 
          areaStyle: {
            normal: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(105, 194, 4, 0.3)' }, 
                { offset: 1, color: 'rgba(105, 194, 4, 0)' }
              ])
            }
          },
          emphasis: {
           focus: 'series'
          },
          data: this.opinionData5, // [82,82,82,82,82,82,87,87,87]
        }]
      })
    },
    drawLine5() {
      let max3 = (Math.max(...this.opinionData6))*2
      let max4 = (Math.max(...this.opinionData7))*1.2
      this.myChart5 = this.$echarts.init(document.getElementById('myChart5'))
      this.myChart5.setOption({
        tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross',
          label: {
            backgroundColor: '#6a7985'
          }
        }
        },
        legend: {
          data: ['接收速率', '发送速率']
        },
        grid: {
          left: '3%',
          right: '4%',
          bottom: '3%',
          containLabel: true
        },
        xAxis: [{
          type: 'category',
          boundaryGap: false,
          data: this.timeArray
        }],
        yAxis: [{
          min: 0,
          max: max3,
          type: 'value',
          name: '接收速率',
          position: 'left',
          alignTicks: true,
          axisLine: {
            show: false,
          },
          axisLabel: {
            formatter: function (value, index) {
              return value.toFixed(3) + 'Kb/s';
            }
          }
        },{
          min: 0,
          max: max4,
          type: 'value',
          name: '发送速率',
          position: 'right',
          alignTicks: true,
          axisLine: {
            show: false,
          },
          axisLabel: {
            formatter: function (value, index) {
              return value.toFixed(3) + 'Kb/s';
            }
          }
        }],
        series: [{
          name: '接收速率',
          type: 'line',
          yAxisIndex: 0,
          itemStyle : {  
	          normal : {  
	            color:'rgba(18, 149, 236, 0.8)',  
	            lineStyle: {
                color: 'rgba(18, 149, 236, 0.5)'
              }, 
            }  
	        },  
          areaStyle: {
            normal: {
              color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
                { offset: 0, color: 'rgba(18, 149, 236, 0.3)' }, 
                { offset: 1, color: 'rgba(18, 149, 236, 0)' } 
              ])
            }
          },
          emphasis: {
            focus: 'series'
          },
          data: this.opinionData6,
        },
        {
          name: '发送速率',
          type: 'line',
          yAxisIndex: 1,
          itemStyle : {  
	          normal : {  
	            color:'rgba(105, 194, 4, 0.8)',  
	            lineStyle: {
                color: 'rgba(105, 194, 4, 0.5)'
              }, 
            }  
	      }, 
        areaStyle: {
          normal:{
            color: new this.$echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(105, 194, 4, 0.3)' }, 
              { offset: 1, color: 'rgba(105, 194, 4, 0)' }
            ])
          }
        },
        emphasis: {
          focus: 'series'
        },
        data: this.opinionData7,//[0.05, 0.04, 0.03, 0.05, 0.02, 0.02, 0.01,0.02, 0.01,0.03, 0.05, 0.02]
        }]
      })
    },
  }
}
</script>

<style lang="less" scoped>
.outer{
  margin-top: 1.3%;
}
.float{
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 16%;
  height: 200px;
  float: left;
  margin-top: 1%;
  margin-left: 1.6%;
}
.float_1{
  width: 18.5%;
  height: 200px;
  float: left;
  margin-top: 1%;
  margin-left: 1.5%;
}
.float_11{
  width: 10.5%;
  height: 200px;
  float: left;
  margin-top: 1%;
  margin-left: 1.5%;
}
.float_2{
  // background-color: rgb(255, 255, 255);
  // border-radius: 10px;
  // box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 30%;
  height: 200px;
  float: left;
  margin-top: 1%;
  margin-left: 1.5%;
}
.float2{
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 100%;
  height: 95px;
  float: left;
  margin-left: 1.5%;
}
.float3{
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 100%;
  height: 95px;
  float: left;
  margin-left: 1.5%;
  margin-top: 10px;
}
.float2_2{
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 100%;
  height: 95px;
  float: left;
  margin-left: 1.5%;
}
.float3_2{
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 100%;
  height: 95px;
  float: left;
  margin-left: 1.5%;
  margin-top: 2.6%;
}
.floatSecond{
  background-color: rgb(255, 255, 255);
  border-radius: 10px;
  box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  width: 48%;
  height: 500px;
  float: left;
  margin-left: 1.6%;
  margin-top: 1%;
  margin-bottom: 2%;
}
.tit{
  color: rgb(70, 70, 70);
  font-size: 20px;
  font-weight: 600;
  text-align: center;
  margin-top: 8%;
}
.tit_container{
  color: rgb(70, 70, 70);
  font-size: 20px;
  font-weight: 600;
  text-align: center;
  margin-top: 10px;
}
.tit_2{
  color: rgb(70, 70, 70);
  font-size: 20px;
  font-weight: 600;
  text-align: center;
  margin-top: 5%;
}
.tit_3{
  color: rgb(70, 70, 70);
  font-size: 20px;
  font-weight: 600;
  text-align: center;
  margin-top: 3%;
}
.tit2{
  color: rgb(70, 70, 70);
  font-size: 25px;
  font-weight: 600;
  text-align: center;
}
.num{
  color: rgb(70, 70, 70);
  font-size: 30px;
  font-weight: 600;
  text-align: center;
}
.num2{
  color: rgb(112, 112, 112);
  font-size: 23px;
  font-weight: 600;
  text-align: center;
  margin-top: -5%;
}
.num2_2{
  color: rgb(112, 112, 112);
  font-size: 23px;
  font-weight: 600;
  text-align: center;
  margin-top: -2%;
}
.unit{
  color: rgb(70, 70, 70);
  font-size: 65px;
  font-weight: 600;
  margin-top: -30%;
  text-align: center;
}
</style>
