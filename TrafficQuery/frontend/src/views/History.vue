<template>
  <div class="page-fill">
    <div class="card table-card" v-loading="loading">
      <div class="table-head">
        <span class="muted">共 {{ total }} 条查询记录</span>
        <el-button text type="primary" :loading="loading" @click="load">刷新</el-button>
      </div>
      <el-table :data="rows" style="width: 100%">
        <template #empty>
          <el-empty description="暂无查询记录" />
        </template>
        <el-table-column prop="from" label="起点" />
        <el-table-column prop="to" label="终点" />
        <el-table-column prop="time" label="查询时间" width="180" align="center" />
        <el-table-column prop="count" label="方案数" width="100" align="center" />
        <el-table-column label="操作" width="120" align="center">
          <template #default="{ row }">
            <el-button
              v-if="canQueryAgain(row)"
              text
              type="primary"
              @click="again(row)"
            >
              再次查询
            </el-button>
            <el-tag v-else type="info" size="small">站点已删除</el-tag>
          </template>
        </el-table-column>
      </el-table>

      <div v-if="total > pageSize" class="pager">
        <el-pagination
          v-model:current-page="page"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next, jumper"
          background
          @current-change="load"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { getHistory } from '../api/metro'

const router = useRouter()

const pageSize = 10          // 每页 10 条
const page = ref(1)
const rows = ref([])
const total = ref(0)
const loading = ref(false)

function formatTime(value) {
  if (!value) return ''
  return String(value).replace('T', ' ').slice(0, 19)
}

async function load() {
  loading.value = true
  try {
    const { data } = await getHistory({
      limit: pageSize,
      offset: (page.value - 1) * pageSize,
    })
    total.value = data.total ?? 0
    // 数据变少时（如换了账号）把页码拉回最后一页
    const maxPage = Math.max(1, Math.ceil(total.value / pageSize))
    if (page.value > maxPage) {
      page.value = maxPage
      return load()
    }
    rows.value = (data.items || []).map((item) => ({
      query_id: item.query_id,
      from_station_id: item.from_station_id,
      to_station_id: item.to_station_id,
      from: item.from_station,
      to: item.to_station,
      time: formatTime(item.query_time),
      count: item.result_count,
    }))
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    loading.value = false
  }
}

onMounted(load)

function again(row) {
  router.push({ name: 'query', query: { from: row.from, to: row.to } })
}

function canQueryAgain(row) {
  return row.from_station_id != null && row.to_station_id != null
}
</script>

<style scoped>
.table-card { padding: 10px 14px; }
.table-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 6px 10px;
  font-size: 13px;
}
.pager { display: flex; justify-content: center; padding: 16px 0 6px; flex-shrink: 0; }
</style>
