<template>
  <MyContainer class="container">
    <MyHeader class="header">
    <el-input
      v-model="namespace"
      style="width: 200px; margin-right: 20px"
      size="medium"
      class="input"
      placeholder="请输入命名空间名称"
      clearable
      @clear="clearClick"
      @keyup.enter.native="getList"
    />
    <el-button
      size="medium"
      type="primary"
      @click="getList"
    >查询</el-button>
    <el-button size="medium" @click="resetList">重置</el-button>
    <el-button 
      size="medium"
      type="primary"
      style="position:absolute;right:80px;"
      @click="OpenNewApp"
    >新增应用</el-button>
    <el-dialog title="新增应用" :visible.sync="NewApp" width="600px" :close-on-click-modal="false" style="padding:50px">
      <div>
        <el-form>
          <el-form-item label="配置文件:">
            <el-input
              v-model="deploymentyaml"
              type="textarea"
              :autosize="{ minRows: 2, maxRows: 100}"
              style="margin-left: 20px;width: 450px;"
              size="medium"
              class="input"
              placeholder="请输入yaml配置字符串"
              clearable
              @clear="clearClick"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" style="margin-left: 390px;" @click="creatNewApp">确 认</el-button>
            <el-button type="info" style="margin-left: 20px;" @click="CloseNewApp">取 消</el-button>
          </el-form-item>
        </el-form>
      </div>
    </el-dialog>
    </MyHeader>
    <MyMain class="main">
    <el-table
      v-loading="loading"
      class="common-table"
      :data="list"
      stripe
      header-cell-class-name="listHeaderCell"
      :header-cell-style="{ color: '#696969' }"
    >
      <el-table-column prop="nameSpace" label="命名空间" min-width="110" show-overflow-tooltip />
      <el-table-column prop="name" label="应用名称" min-width="110" show-overflow-tooltip />
      <el-table-column prop="id" label="ID" min-width="200" show-overflow-tooltip />
      <el-table-column prop="replicasStatus" label="状态" min-width="100" show-overflow-tooltip />
      <el-table-column prop="readyReplicas" label="就绪副本数" min-width="100" />
      <el-table-column prop="creationTimestamp" label="创建时间" width="180" />
      <el-table-column label="操作" width="200">
        <template slot-scope="scope">
          <el-button
            type="primary"
            size="mini"
            style="height: 22px; padding: 0 10px"
            :loading="scope.row.syncLoading"
            @click="OpenDetails(scope.row)"
          >详情</el-button>
          <!-- <el-button
            slot="reference"
            type="danger"
            style="height: 22px; padding: 0 10px"
            size="mini"
            @click="deleteData(scope.$index, scope.row)"
          >删除</el-button> -->
          <el-popover
              :ref="`popover-delete-${scope.$index}`"
              placement="top"
              width="300"
              style="margin-left: 10px"
            >
              <p>是否确认删除？</p>
              <div style="text-align: right; margin: 0">
                <el-button
                  size="mini"
                  type="text"
                  @click="
                    scope._self.$refs[
                      `popover-delete-${scope.$index}`
                    ].doClose()
                  "
                >取消</el-button>
                <el-button
                  type="primary"
                  size="mini"
                  @click="deleteData(scope.$index, scope.row)"
                >确定</el-button>
              </div>
              <el-button
                slot="reference"
                type="danger"
                style="height: 22px; padding: 0 10px"
                size="mini"
              >删除</el-button>
            </el-popover>
        </template>
      </el-table-column>
    </el-table>
    <el-dialog title="应用详细信息" :visible.sync="Details" width="600px" :close-on-click-modal="false" style="padding:50px">
      <div>
         <el-form :model="detailList" ref="detailForm" :label-position="right" label-width="100px">
            <el-form-item  label="运行时间">
              <el-input v-model="detailList.age" style="width: 95%" disabled></el-input>
            </el-form-item>
            <el-form-item  label="副本数">
              <el-input v-model="detailList.replicas" style="width: 95%" disabled></el-input>
            </el-form-item>
            <el-form-item  label="资源版本">
              <el-input v-model="detailList.resourceVersion" style="width: 95%" disabled></el-input>
            </el-form-item>
            <!-- <el-form-item>
              <el-button type="primary" style="margin-left: 260px;" @click="CloseDetails">确 认</el-button>
              <el-button type="info" style="margin-left: 20px;" @click="CloseDetails">取 消</el-button>
            </el-form-item> -->
        </el-form>
      </div>
    </el-dialog>
    <el-row type="flex" justify="end" style="margin-top: 30px">
      <el-pagination
        background
        layout="total, sizes, prev, pager, next"
        :page-sizes="[10, 15, 20]"
        :page-size="pageSize"
        :current-page.sync="pageNum"
        :total="totalCount"
        @current-change="changePage"
        @size-change="sizeChange"
      />
    </el-row>
    </MyMain>
</MyContainer>
</template>

<script>
import pagePermissionMixin from '@/views/mixin/pagePermission.js'
import pageQueryMixin from '@/views/mixin/pageQuery.js'
import MyContainer from '@/components/Layout01/MyContainer.vue'
import MyHeader from '@/components/Layout01/MyHeader.vue'
import MyMain from '@/components/Layout01/MyMain.vue'
import { getDeployment,getDeploymentPage,createDeployment,deleteDeployment } from '@/api/appManage'

export default {
name: 'DeviceManage',
components: {
  MyContainer,
  MyHeader,
  MyMain
},
mixins: [pagePermissionMixin, pageQueryMixin],
data() {
  return {
    NewApp: false,
    deploymentyaml:"",
    namespace:'',  
    Details:false,
    detailList:[]
  }
},
created() { },
mounted() { },
methods: {
  getList() {
    this.handleRequestAndResp(getDeploymentPage,{
        namespace: this.namespace,
        page: this.pageNum,
        number: this.pageSize
      }),
    getDeploymentPage({
        namespace: this.namespace,
        page: 1,
        number: 500
    }).then((res) => {
      if (res) {
         this.totalCount = res.length
      }
      if(res.length == 0){
        this.$message.error('命名空间不存在')
      }
    })
  },
  createyaml() {
      let data = {
        declare:this.deploymentyaml
      }
      createDeployment(data).then(res => {
           if (res.code !== 400&409) {
             console.log(res),
             this.$message.success('创建成功')
           }
      })
  },

  deleteData(index, row){
    this.deleteInfo = row
    let data = {
      deployment_name:this.deleteInfo.name
      }
      deleteDeployment(data).then(res => {
           if (res.code !== 400) {
             console.log(res),
             this.$message.success('删除成功')
           }
      }),
      this.$refs[`popover-delete-${index}`].doClose();
      setTimeout(() => {
        this.getList();
      }, 1000);
  },

  resetList(){
    this.namespace = ''
    this.getList()
  },
  OpenNewApp() {
    this.NewApp = true
  },
  CloseNewApp() {
    this.NewApp = false,
    this.deploymentyaml = ''
  },
  creatNewApp() {
    this.createyaml()
    this.NewApp = false,
    this.deploymentyaml = '',
    setTimeout(() => {
        this.getList();
      }, 1000);
  },
  OpenDetails(row) {
    this.detailList = row
    this.Details = true
  },
  CloseDetails() {
    this.Details = false
  }
}
}
</script>

<style lang="less" scoped>
</style>