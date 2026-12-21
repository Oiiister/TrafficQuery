<template>
  <div>
    <div class="page-head">
      <div>
        <h2>查询历史</h2>
        <p>记录你查过的起点、终点与方案数量</p>
      </div>
    </div>

    <div class="card table-card">
      <el-table :data="rows" style="width: 100%">
        <el-table-column prop="from" label="起点" />
        <el-table-column prop="to" label="终点" />
        <el-table-column prop="time" label="查询时间" width="180" />
        <el-table-column prop="count" label="方案数" width="100" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button text type="primary" @click="again(row)">再次查询</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const rows = [
  { from: '循礼门', to: '中南路', time: '2026-12-21 13:20', count: 3 },
  { from: '汉口火车站', to: '武昌火车站', time: '2026-12-21 12:58', count: 2 },
  { from: '紫阳湖', to: '司门口黄鹤楼', time: '2026-12-20 18:31', count: 1 },
]

function again(row) {
  router.push({ name: 'query', query: { from: row.from, to: row.to } })
}
</script>

<style scoped>
.table-card { padding: 10px 14px; }
</style>
