<template>
  <scale-box :wrapper-color="'#1C1C1C'" @scale-change="scaleChange">
    <div class="container">
      <img src="~@/assets/situation/header.png" class="bigTitle">
        <p class="mainTitle">星&nbsp;载&nbsp;边&nbsp;缘&nbsp;云&nbsp;资&nbsp;源&nbsp;管&nbsp;控&nbsp;平&nbsp;台</p>
      <p class="time">{{ year }}年{{ month }}月{{ day }}日&nbsp;{{ hour }}:{{ mint }}&nbsp;{{ week }}</p>
      <p class="router" @click="System">进入系统</p>
      <img src="~@/assets/situation/title.png" class="title">
      <p class="equipmentTitle">设备统计</p>
      <div class="equipment">
        <p class="equipmentSum">数据汇总</p>
        <div class="UserEquipment">
          <p class="UserEquipmentNum">{{ MarginDeploymentNum }}</p>
          <p class="UserEquipmentTitle">边缘节点</p>
        </div>
        <div class="EdgeEquipment">
          <p class="EdgeEquipmentNum">{{ PodNum }}</p>
          <p class="EdgeEquipmentTitle">容器</p>
        </div>
        <p class="CenterCloud">控制中心</p>
        <div class="CenterCloudBox">
          <p class="EquipmentNum">节点总数：<span class="CenterCloudNum">1</span>台</p>
          <p class="BrokeNum">故障节点：<span class="CenterCloudNum">0</span>台</p>
          <p class="RunningDay">已运行天数：<span class="CenterCloudNum">{{ CoreCloudDay }}</span>天</p>
        </div>
      </div>
      <img src="~@/assets/situation/title.png" class="title2">
      <p class="WarningTitle">容器信息</p>
      <div class="background2">
        <div class="Warning">
          <div id="myChart" style="width:400px;height:300px;float:left;zoom:1.0" />
        </div>
      </div>
      <img src="~@/assets/situation/title.png" class="title3">
      <p class="ResourceTitle">资源余量</p>
      <div class="background3">
        <div class="Resource">
          <div id="myChart2" style="width:481px;height:260px;float:left;zoom:1.0" />
        </div>
      </div>
      <img src="~@/assets/situation/title.png" class="title4">
      <p class="HealthTitle">节点健康</p>
      <div class="background4">
        <div class="Health">
          <div id="myChart3" style="width:400px;height:240px;float:left;zoom:1.0" />
        </div>
      </div>
      <img src="~@/assets/situation/title.png" class="title5">
      <p class="ApplicationTitle">应用健康</p>
      <div class="background5">
        <div class="Application">
          <div id="myChart4" style="width:400px;height:230px;float:left;zoom:1.0" />
        </div>
      </div>
      <img src="~@/assets/situation/title.png" class="title6">
      <p class="LoadTitle">负载情况</p>
      <div class="background6">
        <div class="Load">
          <div id="myChart5" style="width:400px;height:260px;float:left;zoom:1.0" />
        </div>
      </div>
      <p class="LoadFont">资源池</p>
      <img src="~@/assets/situation/title.png" class="title7">
      <p class="NwarningTitle">实时告警</p>
      <div class="background7">
        <div class="Nwarning">
          <el-table :data="tableData" height="500" style="width: 100%" :row-style="{height: '40px'}" :row-class-name="tableRowClassName" :header-cell-style="{background:'rgb(14, 34, 70)'}">
            <el-table-column prop="num" label="编号" width="85" align="center" />
            <el-table-column prop="warn" label="告警内容" width="150" align="center" />
            <el-table-column prop="sate" label="状态" />
          </el-table>
        </div>
      </div>
      <p class="num">报文实时数量</p>
      <!-- <div class="danwei" v-html="'百万&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;十万&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;万&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;千'" /> -->
       <p class="count">{{ MesNum }}</p>
      <!-- <div id="box">
        <div id="con1" ref="con1" :class="{ anim: animate == true }">
          <p v-for="(item, index) in items" :key="index" class="RollingNum">{{ item.name }}</p>
        </div>
      </div> -->
      <p class="danwei2">pack</p>
    </div>
  </scale-box>
</template>

<script>
import ScaleBox from '@/components/ScaleBox/index'
import { getDeploymentList, getNode, getNodeRes, getCloudNode, getPod, getMessageNum, getWarnMessage } from '@/api/dashboard'
export default {
  name: 'Situation',
  components: {ScaleBox},
  data() {
    return {
      myChart: '',
      opinion: ['PodScheduled', 'Ready', 'NotReady', 'Initialized'],
      opinionData: [
        { value: 0 },
        { value: 0 },
        { value: 0 },
        { value: 0 }
      ],
      tableData: [],
      month: '',
      year: '',
      day: '',
      hour: '',
      mint: '',
      week: '',
      animate: false,
      items: [
        { name: '0' },
        { name: '1' },
        { name: '2' },
        { name: '3' },
        { name: '4' },
        { name: '5' },
        { name: '6' },
        { name: '7' },
        { name: '8' },
        { name: '9' }
      ],
      // api
      MarginDeploymentNum: '',
      CoreCloudDay: '',
      PodNum: null,
      Pods: [],
      MesNum: '', // 报文数量
      chart3Data: [
        { value: 0, name: '正常' },
        // { value: 0, name: '预警' },
        { value: 0, name: '离线' },
        { value: 0, name: '其他' }
      ],
      chart4Data: [
      { value: 0, name: '正常' },
        // { value: 0, name: '预警' },
        { value: 0, name: '离线' },
        { value: 0, name: '其他' }
      ],
      LoadStatus: [
        { value: 10 }
      ],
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
      hover14: false
    }
  },
  created() { },
  mounted: function() {
    this.getCurrentTime()
    this.created()
    this.getMarginDeployment()
    this.getCoreCloudDay()
    this.getNodeHealth()
    this.getDeploymentHealth()
    this.getPods()
    this.getLoadStatus()
    this.getResLeft()
    this.timer1 = setInterval(this.scroll, 1000)
    // 新加的
    this.getPodNum()
    this.getMesNum()
    this.getWarnMes()
  },
  methods: {
    /**
     * @description: 缩放容器变化
     * @param {*} val
     * @return {*}
     */
     scaleChange(val) {
      this.$refs.providerTopo.scaleChangeHandle()
    },
    // 接口
    getPodNum() {
      getPod().then(res => {
        this.PodNum = res.length
      })
    },
    getMesNum() {
      getMessageNum().then( res=> {
        //console.log('报文数量', res)
        this.MesNum = res.value[1]
      })
    },
    getWarnMes() {
      getWarnMessage().then( res=> {
        for(let i=0; i<res.length; i++){
          this.tableData[i] = {num: res[i].labels.NodeName, warn:res[i].labels.alertname, sate:res[i].state}
        }
        this.tableData = JSON.parse(JSON.stringify(this.tableData))
        console.log('告警信息', res)//this.tableData
      })
    },
    getLoadStatus() { // 负载情况
      getNodeRes().then(res => {
        this.LoadStatus[0].value = parseInt(((res.cpuPercent + res.memoryPercent) / 2) * 100)
        this.$nextTick(() => {
          this.drawLine5()
        })
      })
    },
    getResLeft() { // 资源余量
      getNodeRes().then(res => {
        this.CPUList[0] = res.memoryCapacity - res.memoryUsage
        this.CPUList[1] = res.cpuCapacity - res.cpuUsage
        this.memoryList[0] = res.memoryUsage
        this.memoryList[1] = res.cpuUsage
        this.$nextTick(() => {
          this.drawLine2()
        })
      })
    },
    getMarginDeployment() {
      getNode().then(res => {
        this.MarginDeploymentNum = res.length
      })
    },
    getCoreCloudDay() {
      getCloudNode().then(res => {
        this.CoreCloudDay = res[0].runningTime.slice(0, 2)
      })
    },
    getNodeHealth() {
      getNode().then(res => {
        //console.log('节点健康', res)
        for (let i = 0; i < res.length; i++) {
          if (res[i].status === 'Ready') {
            this.chart3Data[0].value++
          }
        }
        this.$nextTick(() => {
          this.drawLine3()
        })
      })
    },
    getDeploymentHealth() {
      getDeploymentList().then(res => {
        // console.log('应用健康', res)
        for (let i = 0; i < res.length; i++) {
          if (res[i].replicasStatus === 'Ready') {
            this.chart4Data[0].value++
          }
        }
        this.$nextTick(() => {
          this.drawLine4()
        })
      })
    },
    getPods() {
      getPod().then(res => {
        for (let i = 0; i < res.length; i++) {
          if (res[i].status === 'PodScheduled') {
            this.opinionData[0].value++
          }
          if (res[i].status === 'Ready') {
            this.opinionData[1].value++
          }
          if (res[i].status === 'ContainersNotReady') {
            this.opinionData[2].value++
          }
          if (res[i].status === 'Initialized') {
            this.opinionData[3].value++
          }
        }
        this.$nextTick(() => {
          this.drawLine()
        })
      })
    },

    // others
    scroll() {
      const con1 = this.$refs.con1
      con1.style.marginTop = '-60px' // 设置style样式 向上移动30px
      this.animate = !this.animate
      var that = this // 在异步函数中会出现this的偏移问题，此处一定要先保存好this的指向
      setTimeout(function() {
        that.items.push(that.items[0]) // 尾部追加数组的第一个，放到数组最后
        that.items.shift() // 删除第一个元素
        con1.style.marginTop = '0px' // 设置style样式 向上移动30px 再回到原位
        that.animate = !that.animate // 这个地方如果不把animate 取反会出现消息回滚的现象，此时把ul 元素的过渡属性取消掉就可以完美实现无缝滚动的效果了
      }, 500)
    },
    System() {
      this.$router.push('/dashboard')
      // clearInterval(this.timer1)
      this.destroyed()
    },
    tableRowClassName({ row, rowIndex }) {
      if (rowIndex % 2 === 0) {
        return 'success-row'
      }
      return 'nor'
    },
    getCurrentTime() {
      // 获取当前时间并打印
      // var _this = this
      this.year = new Date().getFullYear()
      this.month = new Date().getMonth() + 1
      this.day = new Date().getDate()
      const wk = new Date().getDay()
      this.hour = new Date().getHours()
      this.mint = new Date().getMinutes() < 10 ? '0' + new Date().getMinutes() : new Date().getMinutes()
      const weeks = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
      this.week = weeks[ wk ]
      // console.log('第一次的时间', this.year, this.month, this.day, this.hour, this.mint, this.week)
    },
    created() {
      this.ReckonTime()
    },
    destroyed() {
      clearInterval(this.Polling)
      console.log('停止改变时间')
    },
    ReckonTime() {
      this.Polling = setInterval(() => {
        this.year = new Date().getFullYear()
        this.month = new Date().getMonth() + 1
        this.day = new Date().getDate()
        this.hour = new Date().getHours()
        const wk = new Date().getDay()
        this.mint = new Date().getMinutes() < 10 ? '0' + new Date().getMinutes() : new Date().getMinutes()
        const weeks = ['星期日', '星期一', '星期二', '星期三', '星期四', '星期五', '星期六']
        this.week = weeks[ wk ]
        // console.log(this.year, this.month, this.day, this.hour, this.mint, this.week, '获取时间')
      }, 10000)
    },
    drawLine() {
      this.myChart = this.$echarts.init(document.getElementById('myChart'))
      this.myChart.setOption({
        tooltip: {
          trigger: 'item',
          formatter: '{b} : {c}'
        },
        xAxis: {
          axisLabel: {
            interval: 0,
            show: true,
            textStyle: {
              color: 'rgb(255, 255, 255)', // 这里是改变字体颜色
              fontSize: 15 // 字体大小
            }
          },
          offset: 2,
          axisLine: {
            show: true, // 是否显示X轴线
            lineStyle: {
              color: 'rgb(252, 252, 252, 0.445)', // Y轴线颜色
              width: 1 // 线的大小
              // type: 'solid' // Y轴线的类型
            }
          },
          axisTick: {
            show: false // 隐藏，不显示
          },
          data: this.opinion
        },
        yAxis: {
          type: 'value',
          name: '单位/条',
          nameTextStyle: {
            color: 'white',
            padding: [0, -600, 0, 0]
          },
          max: 15,
          min: 0,
          interval: 3,
          axisLabel: {
            show: true,
            textStyle: {
              color: 'rgb(255, 255, 255)', // 这里是改变字体颜色
              fontSize: 12 // 字体大小
            }
          },
          axisLine: {
            show: true, // 是否显示Y轴线
            lineStyle: {
              color: 'rgb(252, 252, 252, 0.445)', // Y轴线颜色
              width: 1 // 线的大小
              // type: 'solid' // Y轴线的类型
            }
          },
          offset: -4,
          splitLine: {
            show: true,
            lineStyle: {
              type: 'solid', // dashed
              color: 'rgb(252, 252, 252, 0.445)'
            }
          },
          axisTick: {
            show: false // 隐藏，不显示
          }
        },
        series: [{
          name: '评估概率',
          type: 'bar',
          barGap: '0%',
          barCategoryGap: '0%',
          barWidth: '50%', // 柱形粗细
          data: this.opinionData,
          // datasetIndex: 1,
          label: {
            normal: {
              show: true,
              textStyle: {
                color: 'white'
              },
              position: 'top'
            },
            formatter: '{@value}'
          },
          itemStyle: {
            // barBorderRadius: [3, 3, 0, 0],
            emphasis: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(26, 230, 26, 0.5)'
            },
            color: function(params) {
              var colorList = ['#d42727', '#ffc64b', '#b2bfe5', '#EE9201', '#29AAE3', '#fd80a8', '#0AAF9F']
              return colorList[params.dataIndex]
            }
          }
        }]
      })
    },
    drawLine2() {
      // 基于准备好的dom，初始化echarts实例
      const myChart2 = this.$echarts.init(document.getElementById('myChart2'))
      // 监听屏幕变化自动缩放图表
      window.addEventListener('resize', function() { myChart2.resize() })
      // 绘制图表
      myChart2.setOption({
        color: ['#74d1fd', '#009ae4', '#0071c1'],
        // 设置图表的位置
        grid: {
          x: 40, // 左间距
          y: 60, // 上间距
          x2: 50, // 右间距
          y2: 30, // 下间距
          containLabel: true // grid 区域是否包含坐标轴的刻度标签, 常用于『防止标签溢出』的场景
        },
        // 提示框组件
        tooltip: {
          trigger: 'axis', // 触发类型, axis: 坐标轴触发
          axisPointer: {
            // 指示器类型  'line' 直线指示器 'shadow' 阴影指示器 'none' 无指示器 'cross' 十字准星指示器。
            // 其实是种简写，表示启用两个正交的轴的 axisPointer。
            type: 'none'
          },
          textStyle: {
            color: '#cdd3ee' // 文字颜色
          },
          // 提示框浮层内容格式器，支持字符串模板和回调函数两种形式
          // 折线（区域）图、柱状（条形）图、K线图 : {a}（系列名称），{b}（类目值），{c}（数值）, {d}（无）
          formatter: '{b}<br />{a0}: {c0}<br />{a1}: {c1}'
        },
        // 图例组件
        legend: {
          textStyle: { // 文本样式
            fontSize: 12,
            color: 'white'
          },
          right: 50, // 定位
          top: 20,
          data: ['已占用', '未使用'] // 图例的数据数组
        },
        // X轴
        xAxis: {
          type: 'value', // 坐标轴类型,   'value' 数值轴，适用于连续数据
          // 坐标轴刻度
          axisTick: {
            show: false // 是否显示坐标轴刻度 默认显示
          },
          // 坐标轴轴线
          axisLine: { // 是否显示坐标轴轴线 默认显示
            show: true, // 是否显示坐标轴轴线 默认显示
            lineStyle: {
              color: 'rgb(252, 252, 252, 0.445)', // Y轴线颜色
              width: 1 // 线的大小
              // type: 'solid' // Y轴线的类型
            }
          },
          // 坐标轴在图表区域中的分隔线
          splitLine: {
            show: true, // 是否显示分隔线。默认数值轴显示
            lineStyle: {
              color: 'rgb(252, 252, 252, 0.445)', // Y轴线颜色
              width: 1 // 线的大小
              // type: 'solid' // Y轴线的类型
            }
          },
          // 坐标轴刻度标签
          axisLabel: {
            show: false, // 是否显示刻度标签 默认显示
            textStyle: {
              color: 'rgb(255, 255, 255)', // 这里是改变字体颜色
              fontSize: 15 // 字体大小
            }
          }
        },
        yAxis: [
          // 左侧Y轴
          {
            type: 'category', // 坐标轴类型,  'category' 类目轴，适用于离散的类目数据，为该类型时必须通过 data 设置类目数据
            name: '单位/万',
            nameTextStyle: {
              color: 'white',
              padding: [0, -60, 0, 0]
            },
            // 坐标轴刻度
            axisTick: {
              show: false // 是否显示坐标轴刻度 默认显示
            },
            // 坐标轴轴线
            axisLine: { // 是否显示坐标轴轴线 默认显示
              show: false // 是否显示坐标轴轴线 默认显示
            },
            // 坐标轴在图表区域中的分隔线
            splitLine: {
              show: false // 是否显示分隔线。默认数值轴显示
            },
            // 坐标轴刻度标签
            axisLabel: {
              show: true, // 是否显示刻度标签 默认显示
              fontSize: 15, // 文字的字体大小
              color: 'white', // 刻度标签文字的颜色
              // 使用字符串模板，模板变量为刻度默认标签 {value}
              formatter: '{value}'
            },
            data: ['存储', '算力'] // 类目数据，在类目轴（type: 'category'）中有效
          },
          // 右侧Y轴
          {
            type: 'category', // 坐标轴类型
            // 坐标轴轴线
            axisLine: {
              show: true,
              lineStyle: {
                color: 'rgb(252, 252, 252, 0.15)', // Y轴线颜色
                width: 1 // 线的大小
              // type: 'solid' // Y轴线的类型
              }
            },
            // 坐标轴刻度
            axisTick: {
              show: false
            },
            // 坐标轴刻度标签
            axisLabel: {
              show: true, // 是否显示刻度标签 默认显示
              fontSize: 15, // 文字的字体大小
              color: 'white', // 刻度标签文字的颜色
              // 使用字符串模板，模板变量为刻度默认标签 {value}
              formatter: '{value}'
            },
            // data: ['ZB', 'PFLOPS']
            data: ['MB', 'm']
          }
        ],
        // 系列列表
        series: [
          {
            type: 'bar', // 系列类型
            name: '已占用', // 系列名称, 用于tooltip的显示, legend 的图例筛选
            // 数据堆叠，同个类目轴上系列配置相同的stack值后，后一个系列的值会在前一个系列的值上相加
            stack: '总量',
            barMaxWidth: 26, // 柱条的最大宽度，不设时自适应
            // 图形上的文本标签
            label: {
              show: true,
              // 标签的位置 left right bottom top inside，绝对的像素值 position: [10, 10]，相对的百分比 position: ['50%', '50%']
              position: 'inside'
            },
            data: this.memoryList // 系列中的数据内容数组
          },
          {
            type: 'bar', // 系列类型
            name: '未使用', // 系列名称, 用于tooltip的显示, legend 的图例筛选
            // 数据堆叠，同个类目轴上系列配置相同的stack值后，后一个系列的值会在前一个系列的值上相加
            stack: '总量',
            barMaxWidth: 26, // 柱条的最大宽度，不设时自适应
            // 图形上的文本标签
            label: {
              show: true,
              // 标签的位置 left right bottom top inside，绝对的像素值 position: [10, 10]，相对的百分比 position: ['50%', '50%']
              position: 'inside'
            },
            data: this.CPUList // 系列中的数据内容数组
          }
        ]
      })
    },
    drawLine3() {
      const myChart3 = this.$echarts.init(document.getElementById('myChart3'))
      // 监听屏幕变化自动缩放图表
      window.addEventListener('resize', function() { myChart3.resize() })
      // 绘制图表
      myChart3.setOption({
        // grid: { containLabel: true },
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b} : {d}%'
        },
        // color: ['#57befa', 'rgb(255, 107, 144)', 'rgb(250, 177, 82)', 'rgb(108, 147, 253)'],
        series: [
          {
            name: '节点健康',
            type: 'pie',
            radius: ['47%', '77%'],
            // avoidLabelOverlap: false,
            center: ['47%', '52%'],
            label: {
              show: true,
              textStyle: {
                color: 'white',
                fontSize: 15
              },
              formatter(param) {
                // correct the percentage
                return param.name + ' (' + param.percent + '%)'
              }
            },
            itemStyle: {
              normal: {
                color: function (colors) {
                  var colorList = [
                  '#009AE4',
                  '#fc8251',
                  '#ef6567',
                  '#91cd77',
                  ];
            return colorList[colors.dataIndex];
          }
        },
      },
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)',
              }
            },
            data: this.chart3Data
          }
        ]
      })
    },
    drawLine4() {
      const myChart4 = this.$echarts.init(document.getElementById('myChart4'))
      // 监听屏幕变化自动缩放图表
      window.addEventListener('resize', function() { myChart4.resize() })
      // 绘制图表
      myChart4.setOption({
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b} : {d}%'
        },
        series: [
          {
            name: '应用健康',
            type: 'pie',
            radius: ['50%', '80%'],
            center: ['43%', '50%' ],
            data: this.chart4Data,
            label: {
              show: true,
              textStyle: {
                color: 'white',
                fontSize: 15
              },
              formatter(param) {
                // correct the percentage
                return param.name+ ' (' + param.percent + '%)'
              }
            },
            itemStyle: {
              normal: {
                color: function (colors) {
                  var colorList = [
                  '#009AE4',
                  '#fc8251',
                  '#ef6567',
                  '#91cd77',
                  ];
            return colorList[colors.dataIndex];
          }
        },
      },
            emphasis: {
              itemStyle: {
                shadowBlur: 10,
                shadowOffsetX: 0,
                shadowColor: 'rgba(0, 0, 0, 0.5)'
              }
            }
          }
        ]
      })
    },
    drawLine5() {
      const myChart5 = this.$echarts.init(document.getElementById('myChart5'))
      // 监听屏幕变化自动缩放图表
      window.addEventListener('resize', function() { myChart5.resize() })
      // 绘制图表
      myChart5.setOption({
        series: [
          {
            startAngle: 200, // 仪表盘起始角度,默认 225。圆心 正右手侧为0度，正上方为90度，正左手侧为180度。
            endAngle: -20, // 仪表盘结束角度,默认 -45
            splitNumber: 8, // 分隔段数
            radius: '100%',
            center: ['50%', '55%'],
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
              fontSize: 15
            },
            detail: {
              valueAnimation: true,
              formatter: '{value} %',
              fontSize: 20,
              offsetCenter: [0, '30%'], // 指示数字的位置
              color: 'inherit'
            },
            data: this.LoadStatus
          }
        ]
      })
    }
  }
}
</script>

<style lang="less" scoped>
.bigTitle{
  position: absolute;
  top: 0px;
  left: 310px;
  width: 1300px;
  height: 100px;
}
.backgroundImg{
  overflow: hidden;
  background: url('~@/assets/situation/background.png') no-repeat center;
    background-size: 100% 100%;
    background-attachment:fixed;
    width: 100%;
    height: 100%;
    position: relative;
}
.container {
  width: 1920px;
  height: 1080px;
  background: url("~@/assets/situation/background.png") no-repeat;
  background-size: 100% 100%;
  position: relative;
}
//圆点
.yuan{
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
.yuan2{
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
.yuan3{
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
.yuan4{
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
.yuan5{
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
.yuan6{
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
.yuan7{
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
.yuan8{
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
.yuan9{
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
.yuan10{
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
.yuan11{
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
.yuan12{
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
.yuan13{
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
.yuan14{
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
.what{
  color: white;
  font-size: 14px;
  font-weight: 600;
  margin-top: 0px;
}
.mainTitle{
  color: white;
  position: absolute;
  top: -32px;
  left: 682px;
  font-size: 40px;
  font-weight: 600;
}
.time{
   color: white;
  position: absolute;
  top: 10px;
  left: 40px;
  font-size: 20px;
  font-weight: 600;
}
.router{
   color: white;
  position: absolute;
  cursor: pointer;
  top: 10px;
  left: 1800px;
  font-size: 20px;
  font-weight: 600;
}
//设备统计-有颜色的底框
.equipment{
  //border: 1px solid white;
  position: absolute;
  background-color: rgba(13, 66, 103, 0.525);
  top: 120px;
  left: 70px;
  width: 380px;
  height: 260px;
}
//设备统计标题背景图
.title{
  position: absolute;
  width: 400px;
  height: 40px;
  top: 80px;
  left: 70px;
}
.equipmentTitle{
  position: absolute;
  top: 65px;
  left: 110px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
.equipmentSum{
  color: rgb(45, 224, 255);
  margin-left: 20px;
  font-size: 18px;
  font-weight: 600;
}
//设备统计-用户设备
.UserEquipment{
  background-color: rgba(173, 255, 254, 0.071);
 /*  margin-top: 20px;
  margin-left: 20px; */
  position: absolute;
  //top: 100px;
  margin-left:20px;
  top: 50px;
  left: 0px;
  width: 160px;
  height: 100px;
}
.UserEquipmentNum{
  color: white;
  font-size: 20px;
  font-weight: 600;
  padding-top: 0px;
  text-align: center;
}
.UserEquipmentTitle{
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
.EdgeEquipment{
  background-color: rgba(173, 255, 254, 0.071);
  /* margin-top: 20px;
  margin-left: 20px; */
  position: absolute;
  //top: 100px;
  margin-left:20px;
  top: 50px;
  left: 170px;
  width: 160px;
  height: 100px;
}
.EdgeEquipmentNum{
  color: white;
  font-size: 20px;
  font-weight: 600;
  padding-top: 0px;
  text-align: center;
}
.EdgeEquipmentTitle{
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
.CenterCloud{
  position: absolute;
  top: 160px;
  left: 0px;
  color: rgb(45, 224, 255);
  margin-left:20px;
  font-size: 18px;
  font-weight: 600;
}
.CenterCloudBox{
  background-color: rgba(173, 255, 254, 0.071);
  position: absolute;
  margin-left:10px;
  top: 160px;
  left: 90px;
  width: 250px;
  height: 85px;
}
.EquipmentNum{
  color:rgb(45, 224, 255);
  font-size: 16px;
  font-weight: 600;
  //padding-bottom: -10px;
  margin-left: 10px;
  margin-bottom: 0;
}
.CenterCloudNum{
  color: white;
  font-size: 18px;
  font-weight: 600;
  margin-right: 10px;
}
.BrokeNum{
  color: rgb(45, 224, 255);
  font-size: 16px;
  font-weight: 600;
  margin-top: 0px;
  margin-bottom: 0;
  margin-left: 10px;
}
.RunningDay{
  color: rgb(45, 224, 255);
  font-size: 16px;
  font-weight: 600;
  padding-top: 1px;
  margin-top: 0;
  margin-left: 10px;
}
//系统警告
.background2{
  position: absolute;
  top: 450px;
  left: 70px;
  width: 380px;
  height: 250px;
  background-color: rgba(13, 66, 103, 0.425);
}
.Warning{
  position: absolute;
  top: -16px;
  left: 0px;
}
.title2{
  position: absolute;
  top: 400px;
  left: 70px;
  width: 400px;
  height: 40px;
}
.WarningTitle{
  position: absolute;
  top: 385px;
  left: 110px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
//资源余量
.background3{
  position: absolute;
  top: 764px;
  left: 70px;
  width: 400px;
  height: 250px;
  background-color: rgba(13, 66, 103, 0.25);
}
.Resource{
  position: absolute;
  top: -15px;
  left: -37px;
}
.title3{
  position: absolute;
  top: 725px;
  left: 70px;
  width: 400px;
  height: 40px;
}
.ResourceTitle{
  position: absolute;
  top: 710px;
  left: 110px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
//节点健康
.Health{
  position: absolute;
  top: 0px;
  left: 13px;
  border: 1px soild white;
}
.background4{
  position: absolute;
  top: 764px;//加了60
  left: 550px;
  width: 380px;
  height: 250px;
  background-color: rgba(13, 66, 103, 0.25);
}
.title4{
  position: absolute;
  top: 725px;
  left: 550px;
  width: 400px;
  height: 40px;
}
.HealthTitle{
  position: absolute;
  top: 710px;
  left: 590px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
//应用健康
.Application{
  position: absolute;
  top: 13px;
  left: 13px;
}
.background5{
  position: absolute;
  top: 764px;
  left: 1005px;
  width: 380px;
  height: 250px;
  background-color: rgba(13, 66, 103, 0.25);
}
.title5{
  position: absolute;
  top: 725px;
  left: 1005px;
  width: 400px;
  height: 40px;
}
.ApplicationTitle{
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
.Load{
  position: absolute;
  top: 10px;
  left: -10px;
}
.background6{
  position: absolute;
  top: 764px;//原有基础加了70
  left: 1470px;//原有基础加了10
  width: 380px;
  height: 250px;
  background-color: rgba(13, 66, 103, 0.25);
}
.title6{
  position: absolute;
  top: 725px;
  left: 1470px;
  width: 400px;
  height: 40px;
}
.LoadTitle{
  position: absolute;
  top: 710px;
  left: 1510px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
.LoadNum{
  position: absolute;
  top: 870px;
  left: 1630px;
  font-size: 13px;
  color: rgb(255, 255, 255);
}
.LoadFont{
  position: absolute;
  top: 970px;
  left: 1635px;
  font-size: 16px;
  font-weight: 600;
  color: rgb(255, 255, 255);
}
//实时报警
.Nwarning{
  position: absolute;
  top: 10px;
  left: 15px;
  width: 350px;
  height:700px;
}
.background7{
  position: absolute;
  top:127px;//原有基础加了10
  left: 1470px;//原有基础加了60
  width: 380px;
  height: 513px;
  background-color: rgba(13, 66, 103, 0.425);
}
.title7{
  position: absolute;
  top: 87px;
  left: 1470px;
  width: 400px;
  height: 40px;
}
.NwarningTitle{
  position: absolute;
  top:72px;
  left: 1510px;
  color: rgb(255, 255, 255);
  font-size: 21px;
  font-weight: 600;
  font-style: italic; // 斜体
  text-shadow: 2px 2px 2px rgba(0, 0, 0, 0.5); // 阴影
}
//实时报警-列表颜色
::v-deep.el-table .success-row {
    background: rgba(17, 53, 99, 0.486);//
  }
  ::v-deep.el-table .nor {
    background: rgba(253, 231, 230, 0);//
  }
::v-deep.el-table, .el-table__expanded-cell {//表格下面
    background-color: transparent;
}
::v-deep.el-table tr {//表头字体
    //background-color: transparent!important;不知道是不是背景颜色
    font-family: "Gill Sans", sans-serif;
    color:white;
    font-size:16px;
}
::v-deep.el-table--enable-row-transition .el-table__body td, .el-table .cell{//表格内容
    //选中时候的颜色？
    background-color: transparent!important;//
    //background-color: rgba(94, 194, 255, 1);
    color:white;
    font-size:15px;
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
::v-deep .el-table th{
  border-color: transparent!important;
}
::v-deep .el-table td{
  border-color: transparent !important;
}
//去掉边框
::v-deep.el-table::before {
  height: 0px;
}
//报文实时数量
.num{
  position: absolute;
  top: 130px;
  left: 660px;
  font-size: 23px;
  font-weight: 500;
  color: white;
}
.danwei2{
  position: absolute;
  top: 130px;
  left: 1180px;//1110
  font-size: 22px;
  font-weight: 600;
  color: white;
}
.count{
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
.RollingNum{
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
