<template>
  <div>
    <template v-if="rows.length">
      <div class="fav-head">
        <span class="muted">共 {{ rows.length }} 个收藏方案</span>
        <el-button text type="primary" :loading="loading" @click="load">刷新</el-button>
      </div>

      <div v-loading="loading">
        <div v-for="item in rows" :key="item.favorite_id" class="plan-card card">
          <div class="plan-head">
            <el-tag :type="tagType(item.transfers)" effect="light">{{ item.type }}</el-tag>
            <span class="plan-meta">
              {{ item.from_station }} → {{ item.to_station }} ·
              {{ item.total_stops }} 站 · 约 {{ item.minutes }} 分钟 · 换乘 {{ item.transfers }} 次
            </span>
            <span class="plan-time muted">{{ formatTime(item.created_at) }}</span>
          </div>

          <div class="segments">
            <template v-for="(seg, i) in item.segments" :key="i">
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

          <div class="plan-actions">
            <el-button text type="primary" @click="again(item)">再次查询</el-button>
            <el-button text type="danger" @click="remove(item)">取消收藏</el-button>
          </div>
        </div>
      </div>
    </template>

    <div v-else class="card empty-card" v-loading="loading">
      <el-empty description="还没有收藏任何方案">
        <el-button type="primary" @click="router.push('/query')">去查询方案</el-button>
      </el-empty>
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

function again(item) {
  router.push({ name: 'query', query: { from: item.from_station, to: item.to_station } })
}

function remove(item) {
  ElMessageBox.confirm('确定取消收藏这条方案吗？', '提示', { type: 'warning' })
    .then(async () => {
      await removeFavoritePlan(item.favorite_id)
      rows.value = rows.value.filter((row) => row.favorite_id !== item.favorite_id)
      ElMessage.success('已取消收藏')
    })
    .catch(() => {})
}
</script>

<style scoped>
.fav-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  font-size: 13px;
}
.plan-card { padding: 20px 22px; margin-bottom: 14px; }
.plan-head { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; flex-wrap: wrap; }
.plan-meta { color: var(--muted); font-size: 12px; }
.plan-time { margin-left: auto; font-size: 12px; }
.segments { display: flex; flex-direction: column; gap: 8px; }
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
.plan-actions { display: flex; justify-content: flex-end; gap: 4px; margin-top: 12px; border-top: 1px dashed var(--border); padding-top: 8px; }
.empty-card { padding: 30px; }
</style>
