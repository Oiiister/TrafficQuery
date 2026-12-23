<template>
  <div class="page-fill">
    <div class="card table-card" v-loading="loading">
      <div class="table-head">
        <span class="muted">共 {{ rows.length }} 个收藏方案</span>
        <el-button text type="primary" :loading="loading" @click="load">刷新</el-button>
      </div>

      <el-table :data="rows" style="width: 100%">
        <template #empty>
          <el-empty description="还没有收藏任何方案">
            <el-button type="primary" @click="router.push('/query')">去查询方案</el-button>
          </el-empty>
        </template>

        <el-table-column type="expand">
          <template #default="{ row }">
            <div class="segments">
              <template v-for="(seg, i) in row.segments" :key="i">
                <div v-if="seg.kind === 'ride'" class="segment">
                  <span class="dot" :style="{ background: seg.color }"></span>
                  <span class="line-name" :style="{ color: seg.color }">{{ seg.line_name }}</span>
                  <span class="seg-text">{{ seg.from_station }} → {{ seg.to_station }}</span>
                  <span class="seg-stops">{{ seg.stops }} 站</span>
                </div>
                <div v-else class="transfer">
                  <el-icon><Switch /></el-icon>
                  <span v-if="seg.same_station">
                    同站换乘 · {{ seg.from_station }} · 约 {{ seg.walk_minutes }} 分钟
                  </span>
                  <span v-else>
                    出站换乘 · {{ seg.from_station }} → {{ seg.to_station }} · 步行约 {{ seg.walk_minutes }} 分钟
                  </span>
                </div>
              </template>
            </div>
          </template>
        </el-table-column>

        <el-table-column prop="from_station" label="起点" min-width="150" />
        <el-table-column prop="to_station" label="终点" min-width="150" />
        <el-table-column label="方案" width="120" align="center">
          <template #default="{ row }">
            <el-tag :type="tagType(row.transfers)" effect="light">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="total_stops" label="站数" width="90" align="center" />
        <el-table-column prop="transfers" label="换乘" width="90" align="center" />
        <el-table-column label="收藏时间" width="180" align="center">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="210" align="center">
          <template #default="{ row }">
            <el-button
              v-if="canQueryAgain(row)"
              text
              type="primary"
              @click="again(row)"
            >
              再次查询
            </el-button>
            <el-button text type="danger" @click="remove(row)">取消收藏</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getFavoritePlans, removeFavoritePlan } from '../api/metro'

const router = useRouter()
const rows = ref([])
const loading = ref(false)

function tagType(transfers) {
  if (transfers === 0) return 'success'
  if (transfers === 1) return 'warning'
  return 'danger'
}

function formatTime(value) {
  return value ? String(value).replace('T', ' ').slice(0, 16) : ''
}

async function load() {
  loading.value = true
  try {
    const { data } = await getFavoritePlans()
    rows.value = data || []
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    loading.value = false
  }
}

onMounted(load)

function again(row) {
  router.push({ name: 'query', query: { from: row.from_station, to: row.to_station } })
}

function canQueryAgain(row) {
  return row.from_station_id != null && row.to_station_id != null
}

function remove(row) {
  ElMessageBox.confirm('确定取消收藏这条方案吗？', '提示', { type: 'warning' })
    .then(async () => {
      await removeFavoritePlan(row.favorite_id)
      rows.value = rows.value.filter((item) => item.favorite_id !== row.favorite_id)
      ElMessage.success('已取消收藏')
    })
    .catch(() => {})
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
.segments { display: flex; flex-direction: column; gap: 8px; padding: 4px 16px 8px 48px; }
.segment { display: flex; align-items: center; gap: 10px; padding: 10px 12px; background: #f8fafc; border-radius: 10px; }
.dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; }
.segment .line-name { font-weight: 700; font-size: 13px; min-width: 56px; }
.seg-text { font-size: 13px; color: #374151; }
.seg-stops { margin-left: auto; color: var(--muted); font-size: 12px; }
.transfer {
  display: flex; align-items: center; gap: 8px; padding: 7px 12px;
  color: #b45309; background: #fffbeb; border: 1px dashed #fcd34d;
  border-radius: 9px; font-size: 12px;
}
</style>
