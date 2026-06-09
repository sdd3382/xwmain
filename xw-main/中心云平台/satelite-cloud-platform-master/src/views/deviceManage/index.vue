<template>
  <MyContainer class="container">
    <MyHeader class="header">
      <el-input
        v-model="name"
        style="width: 200px; margin-right: 20px"
        size="medium"
        class="input"
        placeholder="请输入节点名称"
        clearable
        @clear="clearClick"
        @keyup.enter.native="getList"
      />
      <el-button size="medium" type="primary" @click="getList">查询</el-button>
      <el-button size="medium" @click="resetList">重置</el-button>
      <!-- <el-button 
      size="medium"
      type="primary"
      style="position:absolute;right:80px;"
      @click="OpenRegisterNodes"
    >注册节点</el-button> -->
      <el-dialog
        title="注册节点"
        :visible.sync="RegisterNodes"
        width="600px"
        :close-on-click-modal="false"
        style="padding: 50px"
      >
        <div>
          <el-form>
            <el-form-item label="Token认证:">
              <el-input
                v-model="Token"
                style="margin-left: 20px; width: 450px"
                size="medium"
                class="input"
                placeholder="请输入token"
                clearable
                @clear="clearClick"
                @keyup.enter.native="queryClick"
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" style="margin-left: 390px"
                >确 认</el-button
              >
              <el-button
                type="info"
                style="margin-left: 20px"
                @click="CloseRegisterNodes"
                >取 消</el-button
              >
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
        <el-table-column
          prop="name"
          label="名称"
          min-width="80"
          show-overflow-tooltip
        />
        <el-table-column
          prop="id"
          label="ID"
          min-width="200"
          show-overflow-tooltip
        />
        <el-table-column prop="status" label="状态" min-width="80" />
        <el-table-column prop="ip" label="IP" min-width="100" />
        <el-table-column
          prop="creationTimestamp"
          label="创建时间"
          width="250"
        />
        <el-table-column
          prop="resourceVersion"
          label="边缘侧软件版本"
          min-width="120"
        />
        <el-table-column prop="category" label="节点标签" width="100" />
        <el-table-column label="操作" width="120">
          <template slot-scope="scope">
            <el-button
              type="primary"
              size="mini"
              style="height: 22px; padding: 0 10px"
              :loading="scope.row.syncLoading"
              @click="OpenDetails(scope.row)"
              >详情</el-button
            >
            <!-- <el-button
            slot="reference"
            type="danger"
            style="height: 22px; padding: 0 10px"
            size="mini"
          >删除</el-button> -->
          </template>
        </el-table-column>
      </el-table>
      <el-dialog
        title="节点详细信息"
        :visible.sync="Details"
        width="600px"
        :close-on-click-modal="false"
        style="padding: 50px"
      >
        <div>
          <el-form
            :model="detailList"
            ref="detailForm"
            :label-position="right"
            label-width="100px"
          >
            <el-form-item label="运行时间">
              <el-input
                v-model="detailList.runningTime"
                style="width: 95%"
                disabled
              ></el-input>
            </el-form-item>

            <el-form-item label="CPU核数">
              <el-input
                :value="detailCpuCores"
                style="width: 95%"
                disabled
              ></el-input>
            </el-form-item>

            <el-form-item label="算力得分">
              <el-input
                :value="detailComputeScore"
                style="width: 95%"
                disabled
              />
            </el-form-item>

            <el-form-item label="CPU使用率">
              <el-input
                :value="detailCpuUsage"
                style="width: 95%"
                disabled
              ></el-input>
            </el-form-item>

            <!-- <el-form-item  label="CPU总量">
              <el-input v-model="detailList.cpuCapacity" style="width: 95%" disabled>
                <template #append>m</template>
              </el-input>
            </el-form-item>
            <el-form-item  label="CPU使用量">
              <el-input v-model="detailList.cpuUsage" style="width: 95%" disabled>
                <template #append>m</template>
              </el-input>
            </el-form-item>
            <el-form-item  label="CPU使用率">
              <el-input v-model="detailList.cpuPercent" style="width: 95%" disabled></el-input>
            </el-form-item> -->

            <el-form-item label="内存总量">
              <el-input
                v-model="detailList.memoryCapacity"
                style="width: 95%"
                disabled
              >
                <template #append>MB</template>
              </el-input>
            </el-form-item>
            <el-form-item label="内存使用量">
              <el-input
                v-model="detailList.memoryUsage"
                style="width: 95%"
                disabled
              >
                <template #append>MB</template>
              </el-input>
            </el-form-item>

            <el-form-item label="内存使用率">
              <el-input
                :value="detailMemoryPercentText"
                style="width: 95%"
                disabled
              ></el-input>
            </el-form-item>

            <el-form-item label="硬盘">
              <el-input :value="detailStorageTier" style="width: 95%" disabled>
                <template #append>GB</template></el-input
              >
            </el-form-item>

            <el-form-item label="能耗">
              <el-input
                :value="detailPowerConsumption"
                style="width: 95%"
                disabled
              />
            </el-form-item>
            <el-form-item label="节点得分">
              <el-input :value="detailNodeScore" style="width: 95%" disabled />
            </el-form-item>
            
            <el-form-item label="节点评级">
              <el-input :value="detailNodeRating" style="width: 95%" disabled />  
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
import pagePermissionMixin from "@/views/mixin/pagePermission.js";
import pageQueryMixin from "@/views/mixin/pageQuery.js";
import MyContainer from "@/components/Layout01/MyContainer.vue";
import MyHeader from "@/components/Layout01/MyHeader.vue";
import MyMain from "@/components/Layout01/MyMain.vue";
import {
  getCloudNode,
  getEdgeNode,
  getNodeResource,
  getNodePage,
} from "@/api/deviceManage";

export default {
  name: "DeviceManage",
  components: {
    MyContainer,
    MyHeader,
    MyMain,
  },
  mixins: [pagePermissionMixin, pageQueryMixin],
  data() {
    return {
      RegisterNodes: false,
      Details: false,
      detailList: {},
      Token: "",
      name: "",
    };
  },
  computed: {
    detailCpuUsage() {
      const usage = Number(this.detailList && this.detailList.cpuPercent);
      if (Number.isNaN(usage)) return "-";
      const percentage = usage * 100;
      return `${percentage.toFixed(2)}%`;
    },
    detailCpuCores() {
      const capacity = Number(this.detailList && this.detailList.cpuCapacity);
      if (Number.isNaN(capacity)) return "-";
      return String(capacity / 1000);
    },
    detailComputeScore() {
      const labels = this.detailList.labels;
      const v = labels && labels["ai-compute-tier"];
      return v != null && v !== "" ? String(v) : "测试中";
    },
    detailPowerConsumption() {
      const labels = this.detailList.labels;
      const v = labels && labels["ai-power-tier"];
      return v != null && v !== "" ? String(v) : "-";
    },
    detailMemoryPercentText() {
      const percent = Number(this.detailList && this.detailList.memoryPercent);
      if (Number.isNaN(percent)) return "-";
      return `${(percent * 100).toFixed(2)}%`;
    },
    detailStorageTier() {
      const labels = this.detailList.labels;
      const v = labels && labels["ai-storage-tier"];
      return v != null && v !== "" ? String(v) : "-";
    },
    detailNodeScore() {
      const labels = this.detailList.labels;
      const computeScore = parseFloat(labels && labels["ai-compute-tier"]) || 0;
      const powerStr = (labels && labels["ai-power-tier"]) || "0";
      const powerNum =
        parseFloat(String(powerStr).replace(/[^\d.-]/g, "")) || 0;
      const memory =
        Number(this.detailList && this.detailList.memoryCapacity) || 0;
      const storageTier = Number(labels && labels["ai-storage-tier"]) || 0;
      return Math.round(
        computeScore * 10 + memory * 5 + 10000 - powerNum * 20 + storageTier * 2
      );
    },
    detailNodeRating() {
      const score = this.detailNodeScore;

      return score < 100000 ? "弱" : score < 500000 ? "中" : "强";
    },
  },
  created() {},
  mounted() {},
  methods: {
    getList() {
      this.handleRequestAndResp(getNodePage, {
        name: this.name,
        page: this.pageNum,
        number: this.pageSize,
      }),
        getNodePage({
          name: this.name,
          page: 1,
          number: 500,
        }).then((res) => {
          if (res) {
            this.totalCount = res.length;
          }
          if (res.length == 0) {
            this.$message.error("节点不存在");
          }
        });
    },
    resetList() {
      this.name = "";
      this.getList();
    },
    OpenRegisterNodes() {
      this.RegisterNodes = true;
    },
    CloseRegisterNodes() {
      this.RegisterNodes = false;
    },
    OpenDetails(row) {
      this.detailList = row;
      this.Details = true;
    },
    CloseDetails() {
      this.Details = false;
    },
  },
};
</script>

<style lang="less" scoped></style>
