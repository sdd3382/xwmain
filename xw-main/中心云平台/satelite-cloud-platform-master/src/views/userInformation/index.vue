<template>
  <el-card class="boxUnder">
    <p class="title">用户信息</p>
    <el-row class="tableBox" style="width: 90%; height: 630px;">
      <el-col>
        <div>
          <el-form label-width="30%" ref="detailForm" style="margin-top: 20px;">
            <el-form-item label="用户头像" prop="name">
              <img src="@/assets/information/103357.png" style="width: 100px;height: 100px;">
            </el-form-item>
          </el-form>
          <el-form :model="tableData" label-width="30%" ref="detailForm" style="margin-top: -13.9px;">
            <el-form-item label="用户名称" prop="name">
              <el-input v-model="tableData.name" style="width: 70%; font-size: medium" :disabled="true"></el-input>
            </el-form-item>
            <el-form-item label="用户联系方式" prop="score">
              <el-input v-model="tableData.score" style="width: 70%; font-size: medium" :disabled="true"></el-input>
            </el-form-item>
            <el-form-item label="用户账户余额" prop="account_balance">
              <el-input v-model="tableData.account_balance" style="width: 70%; font-size: medium" :disabled="true"></el-input>
            </el-form-item>
            <el-form-item label="登陆地址" prop="address">
              <el-input v-model="tableData.address" style="width: 70%; font-size: medium" :disabled="true"></el-input>
            </el-form-item>
            <el-form-item label="密码" prop="password">
              <el-input v-model="tableData.password" style="width: 70%; font-size: medium" :disabled="true" show-password></el-input>
            </el-form-item>
          </el-form>
        </div>
      </el-col>
    </el-row>
    <p class="title2"></p>
    <!-- <el-button type="primary" class="button-f" @click="dataConfirm()" style="margin-left: 75%; margin-top: 1%;">提交修改</el-button> -->
    <el-dialog title="修改需求方头像" :visible.sync="showImg" width="35%" :close-on-click-modal="false" style="padding:50px">
          <input type="file" ref="imgInput" @change="handleImgUpload" class="myFileUpload" style="display: none;">
            <el-row class="searchBox" style="width: 100%; height: 30px;">
              <el-col :span="8">
                <el-button @click="$refs.imgInput.click()">选择图片</el-button>
              </el-col>
              <el-col :span="8" :pull=3>
                <p>{{ imgName }}</p>
              </el-col>
              <el-col :span="8"> 
                <el-button type="success" @click="uploadHeadImage" >上传头像</el-button>
              </el-col>
            </el-row>
        </el-dialog>
  </el-card>
</template>

<script>
import { Message } from 'element-ui'
export default {
  name: 'DemanderInformation',
  components: {},
  data() {
    return {
      userimage:'./userInformation/103357.png',
      username: '',
      password: '',
      imgName: '',
      selectedImg: '',
      showImg: false,
      tableData: {
        name: 'user',
        score: 123456789, // Initial score
        account_balance: 0, // Initial account balance
        address: '北京市海淀区',
        password: '123456',
      },
    }
  },
  created() {
  },
  mounted() {
    this.gettableData()
  },
  methods: {
    // 初始页currentPage、初始每页数据数pagesize和数据data
    handleSizeChange(size) { // 更改每页显示几条数据
      this.pagesize = size
    },
    handleCurrentChange(currentPage) { // 点击第几页
      this.currentPage = currentPage
    },
    gettableData() {
      this.username = sessionStorage.getItem('username')
      this.password = sessionStorage.getItem('password')
      let params = {
        "name":  this.username
      }
      getdemname(params).then(res => {
            if (res.code == 200) { 
              this.tableData = res.data
           }
      })
    },
    // 修改头像
    changeImg() {
      this.showImg = true 
    },
    handleImgUpload(event) {
      this.selectedImg = event.target.files[0]
      this.imgName = this.selectedImg.name
    },
    uploadHeadImage() {
      let params = {
        "dms_demander_id": this.tableData.id
      }
      const data = new FormData()
      data.append('file', this.selectedImg)
      icondemregister(params, data).then(res =>{
          if (res.code = 200){
            this.showImg = false
            this.imgName = ''
            this.gettableData()
            Message({
              message: '头像修改成功',
              type: 'success',
              duration: 2000
            });
          }
        }) 
    },
    // 更新信息
    dataConfirm() {
      let renewData = this.tableData
      let params = {
        "id": renewData.id
      }
      let data = {
        "name": renewData.name,
        "score": renewData.score,
        "account_balance": renewData.account_balance,
        "address": renewData.address,
        "password": this.password
      }
      renewdem(params, data).then(res => {
        if (res.code == 200) {
          Message({
              message: '信息修改成功',
              type: 'success',
              duration: 2000
            });
          this.gettableData()
        }
      })
    }
  }
}
</script>

<style lang="less" scoped>
.boxUnder{
  background-color: white; //gray,
  width: 90%;
  height: 820px;
  // border-radius: 16px;
  margin-top: 1%;
  margin-left: 5%;
  //box-shadow: 0px -5px 10px 0px #dad8d81c, -6px 0px 10px 0px #dad8d81c, 6px 0px 10px 0px #dad8d81c, 0px 5px 10px 0px #dad8d81c;
  border: 1px solid rgba(207, 207, 207, 0.445);
}
.title{
  border-bottom: 1px solid rgb(121, 121, 121);
  width: 90%;
  height: 50px;
  font-size: 20px;
  font-weight: 600;
  color: rgb(96,98,102);
  padding-top: 10px;
  padding-left: 16px;
  margin-top: 1.6%;
  margin-left: 5%;
}
.title2{
  border-bottom: 1px solid rgb(121, 121, 121);
  width: 90%;
  color: rgb(96,98,102);
  margin-top: -3%;
  margin-left: 5%;
}
.tableBox{
  margin-top: 40px;
  margin-left: 80px;
}
::v-deep .el-form-item__label {
  font-size: 16px;
}
.el-form-item{
    margin-bottom: 3%;
}
.page{
  margin-left: 1060px;
  margin-top: 20px;
}
</style>
