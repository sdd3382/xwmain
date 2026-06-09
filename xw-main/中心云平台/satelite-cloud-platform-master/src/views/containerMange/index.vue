<template>
  <MyContainer class="container">
  <MyHeader class="header">
    <el-input
      v-model="namespace1"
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
      @click="OpenNewContainer"
    >新增容器</el-button>
    <el-dialog title="新增容器" :visible.sync="NewContainer" width="600px" :close-on-click-modal="false" style="padding:50px">
      <div>
        <el-form>
          <el-form-item label="配置文件:">
            <el-input
              v-model="Container"
              type="textarea"
              :autosize="{ minRows: 2, maxRows: 100}"
              style="margin-left: 20px;width: 450px;"
              size="medium"
              class="input"
              placeholder="请输入配置文件"
              clearable
              @clear="clearClick"
            />
            <!-- @keyup.enter.native="createcontainer" -->
          </el-form-item>
          <el-form-item>
            <el-button type="primary" style="margin-left: 390px;" @click="createcontainer">确 认</el-button>
            <el-button type="info" style="margin-left: 20px;" @click="CloseNewContainer">取 消</el-button>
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
      <el-table-column prop="namespcae" label="命名空间" min-width="120" show-overflow-tooltip />
      <el-table-column prop="name" label="容器名称" min-width="140" show-overflow-tooltip />
      <el-table-column prop="id" label="ID" min-width="200" show-overflow-tooltip />
      <el-table-column prop="node" label="所属节点" min-width="100" />
      <el-table-column prop="status" label="状态" min-width="70" />
      <el-table-column prop="creationTimestamp" label="创建时间" width="200" />
      <el-table-column label="操作" width="200">
        <template slot-scope="scope">
          <el-button
            type="primary"
            size="mini"
            style="height: 22px; padding: 0 10px"
            :loading="scope.row.syncLoading"
            @click="OpenDetails(scope.row)"
          >详情</el-button>
          <el-button
            type="warning"
            size="mini"
            style="height: 22px; padding: 0 10px"
            :loading="scope.row.syncLoading"
            @click="syncClick(scope.$index, scope.row)"
          >监控</el-button>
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
    <el-dialog title="容器详细信息" :visible.sync="Details" width="600px" :close-on-click-modal="false" style="padding:50px">
      <div>
         <el-form :model="detailList" ref="detailForm" :label-position="right" label-width="100px">
            <el-form-item  label="运行时间">
              <el-input v-model="detailList.runningTime" style="width: 95%" disabled></el-input>
            </el-form-item>
            <el-form-item  label="资源版本">
              <el-input v-model="detailList.resourceVersion" style="width: 95%" disabled></el-input>
            </el-form-item>
            <el-form-item  label="hostIP">
              <el-input v-model="detailList.hostIp" style="width: 95%" disabled></el-input>
            </el-form-item>
            <el-form-item  label="podIP">
              <el-input v-model="detailList.podIp" style="width: 95%" disabled></el-input>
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
import { getPod,getPodResource,createPod,deletePod,getPodPage } from '@/api/containerManage'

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
    NewContainer: false,
    Container:"",
    pod_name: "nginx-pod3",
    namespace1:'',
    Details:false,
    detailList:[],
    popoverVisible : false,
  }
},
created() { },
mounted() { 
},
methods: {
  syncClick(index, row){
    this.$router.push({ 
      path: '/resourcemonitoring' ,
      query: {name:row.name, 
        namespace: row.namespcae, 
        node: row.node,
        status: row.status,
        creationTimestamp: row.creationTimestamp,
        runningTime: row.runningTime}
    })
  },
  getList() {
    this.handleRequestAndResp(getPodPage, {
      namespace: this.namespace1,
      page: this.pageNum,
      number: this.pageSize
    }),
    getPodPage({
        namespace: this.namespace1,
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

  createcontainer() {
      let data = {
        declare:this.Container
      }
      createPod(data).then(res => {
           if (res.code !== 400&409) {
             console.log(res),
             this.$message.success('创建成功')
           }
      }),
      this.CloseNewContainer()
      setTimeout(() => {
        this.getList();
      }, 1000);
  },

  deleteData(index, row){
    this.deleteInfo = row
    let data = {
      pod_name:this.deleteInfo.name
      }
      deletePod(data).then(res => {
           if (res.code !== 400) {
             console.log(res),
             this.$message.success('删除成功')
           }
      }),
      this.$refs[`popover-delete-${index}`].doClose();
      setTimeout(() => {
        this.getList();
      }, 2000);
  },

  OpenNewContainer() {
    this.NewContainer = true
  },
  CloseNewContainer() {
    this.NewContainer = false
    this.Container=""
  },
  resetList(){
    this.namespace = ''
    this.getList()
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