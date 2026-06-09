<template>
  <MyContainer class="container">
    <MyHeader class="header">
      <p style="width: 100px" size="medium">服务注册中心</p>      
      <!-- <el-input
        v-model="searchKey"
        style="width: 200px; margin-right: 50px"
        size="medium"
        class="input"
        placeholder="请输入应用名称"
        clearable
        @clear="clearClick"
        @keyup.enter.native="queryClick"
      />
      <p style="width: 60px" size="medium">类型：</p>
      <el-select v-model="value01" placeholder="请选择">
        <el-option
          v-for="item in options01"
          :key="item.value"
          :label="item.label"
          :value="item.label" />
      </el-select>
      <p style="width: 60px; margin-left: 50px" size="medium">节点：</p>
      <el-input
        v-model="searchKey"
        style="width: 200px; margin-right: 50px"
        size="medium"
        class="input"
        placeholder="请输入节点IP或者名称"
        clearable
        @clear="clearClick"
        @keyup.enter.native="queryClick"
      />
      <el-button
        size="medium"
        type="primary"
        @click="queryClick"
      >查询</el-button>
      <el-button size="medium" @click="resetClick">重置</el-button> -->
      <el-button 
        size="medium"
        type="primary"
        style="margin-left: 20px;"
        @click="OpenTaskRegister"
      >服务注册</el-button>
      <el-dialog title="注册服务" :visible.sync="TaskRegister" width="600px" :close-on-click-modal="false" style="padding:50px">
        <div>
          <el-form label-position="right" label-width="100px">
            <el-form-item label="服务名称:">
              <el-input
                v-model="task01"
                style="width: 90%;"
                placeholder="请输入服务名称"
                clearable
              />
            </el-form-item>
            <el-form-item label="服务类型:">
              <el-input
                v-model="task02"
                style="width: 90%;"
                placeholder="请输入服务类型"
                clearable
              />
            </el-form-item>
            <el-form-item label="端口号:">
              <el-input
                v-model="task03"
                style="width: 90%;"
                placeholder="请输入端口号"
                clearable
              />
            </el-form-item>
            <el-form-item label="节点IP:">
              <el-input
                v-model="task04"
                style="width: 90%;"
                placeholder="请输入节点IP"
                clearable
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="margin-left: 290px;" @click="AddTaskRegister">确 认</el-button>
              <el-button type="info" style="margin-left: 20px;" @click="CloseTaskRegister">取 消</el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-dialog>
    </MyHeader>
    <MyMain class="main">
      <div
        style="
          display: grid;
          grid-template-columns: 1fr 1fr 1fr;
          grid-column-gap: 0px;
          grid-row-gap: 20px;
          margin-top: 20px;
        "
      >
        <el-card v-for="(o, index) in card" :key="index"  class="box-card">
          <div slot="header" class="clearfix">
            <span style="font-size: 20px;">{{o.name}}</span>
            <el-button style="float: right;margin-left: 10px" type="danger" size="small" @click="deleteCard(index)">注销</el-button>
            <!-- <el-button style="float: right;" type="primary" size="small">编辑</el-button> -->
          </div>
          <div style="margin-right: 30px;margin-top: 8px;">
            <img src="@/assets/Calculateuninstallation/task01.jpg" alt="" style="width: 30%;max-height: 300px;float: left;">
          </div>
          <div style="margin-left: 40%">
            <p>IP：<span>{{o.ip}}</span></p>
            <p>端口：<span>{{o.port}}</span></p>
            <p>服务类型：<span>{{o.type}}</span></p>
          </div>
        </el-card>
      </div>
      <!-- <el-row type="flex" justify="end" style="margin-top: 30px">
        <el-pagination
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
          :current-page="currentPage4"
          :page-sizes="[10, 20, 30, 40]"
          :page-size="10"
          layout="total, sizes, prev, pager, next, jumper"
          :total="40">
        </el-pagination>
      </el-row> -->
    </MyMain>
  </MyContainer>
</template>

<script>
import MyContainer from '@/components/Layout01/MyContainer.vue'
import MyHeader from '@/components/Layout01/MyHeader.vue'
import MyMain from '@/components/Layout01/MyMain.vue'
import axios from 'axios';

export default {
  name: 'ComputeRegister',
  components: {
  MyContainer,
  MyHeader,
  MyMain
  },
  data() {
    return {
      TaskRegister: false,
      task01:'',
      task02:'',
      task03:'',
      task04:'',
      card:[{
        name:'人脸识别任务1',
        ip:'101.226.4.6',
        port:'32260',
        type:'人脸识别任务'
      }],
      value01: '',
    }
  },
  created() { 
    this.update()
  },
  mounted() { },
  methods: {
    AddTaskRegister(){
      let data ={
        "ip" : this.task04,
        "port" : this.task03,
        "type" : this.task02,
        "name" : this.task01
      }
      axios.post('/register',data).then(res => {
        this.CloseTaskRegister()
        this.update()
        if(res.code==200){
          this.$message.success('注册服务成功')
        }
      })
    },
    update(){
      axios.post('/update').then(res => {
        this.card = res.data
      })
    },
    deleteCard(index) {
      const deletedItem = this.card[index]; 
      let data ={
        "ip" : deletedItem.ip,
        "port" : deletedItem.port,
        "type" : deletedItem.type,
        "name" : deletedItem.name
      }
      axios.post('/delete',data).then(res => {
        this.update()
        if(res.code==200){
          this.$message.success('注销服务成功')
        }
      })
      this.card.splice(index, 1); // 通过索引移除指定的卡片数据
    },
    handleSizeChange(val) {
      console.log(`每页 ${val} 条`);
    },
    handleCurrentChange(val) {
      console.log(`当前页: ${val}`);
    },
    // AddTaskRegister(){
      // let newTask = {
      //   task: this.task01,
      //   node: this.task04,
      //   port: this.task03,
      //   function: this.task02,
      // };
      // 向 card 数组中添加新数据
      // this.card.push(newTask);
    //   this.CloseTaskRegister()
    // },
    OpenTaskRegister() {
      this.TaskRegister = true
    },
    CloseTaskRegister() {
      this.TaskRegister = false
      this.task01 = '',
      this.task02 = '',
      this.task03 = '',
      this.task04 = ''
    }
  }
}
</script>

<style lang="less" scoped>
.box-card{
  margin-left: 20px;
  margin-right: 20px;
}
</style>

