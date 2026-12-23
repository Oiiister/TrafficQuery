<template>
  <div class="line-detail page-fill" v-loading="loading">
    <div v-if="!line" class="card empty-card">
      <el-empty description="线路不存在或加载失败" />
      <div class="empty-actions">
        <el-button type="primary" @click="router.push('/')">返回首页</el-button>
      </div>
    </div>

    <template v-else>
      <div class="line-hero card">
        <div class="line-color" :style="{ background: line.color || '#1677ff' }"></div>
        <div class="line-head-info">
          <div class="line-title">
            <span class="name">{{ line.line_name }}</span>
            <el-tag
              :color="line.color || '#1677ff'"
              effect="dark"
              :style="{ border: 'none', color: tagTextColor(line.color) }"
            >
              {{ line.station_count }} 站
            </el-tag>
            <el-tag v-if="line.status !== 1" type="info" effect="plain">停运</el-tag>
          </div>
          <div class="line-sub">
            首班 {{ hhmm(line.first_time) }} · 末班 {{ hhmm(line.last_time) }}
          </div>
        </div>
      </div>

      <div class="detail-grid">
        <div class="station-card card">
          <div class="card-title">站点序列（上行）</div>
          <el-empty v-if="stations.length === 0" description="暂无站点数据" />
          <ul v-else class="station-list">
            <li
              v-for="station in stations"
              :key="station.station_id"
              class="station-item"
            >
              <span class="station-dot" :style="{ background: line.color || '#1677ff' }"></span>
              <span class="station-name">{{ station.station_name }}</span>
              <el-tag
                v-for="name in station.transfer_lines"
                :key="name"
                size="small"
                type="warning"
                effect="plain"
              >
                换乘 {{ name }}
              </el-tag>
            </li>
          </ul>
        </div>

        <div class="side-card card">
          <div class="card-title">线路信息</div>
          <div class="info-row"><span>线路名称</span><strong>{{ line.line_name }}</strong></div>
          <div class="info-row"><span>车站数量</span><strong>{{ stations.length }} 站</strong></div>
          <div class="info-row"><span>首班时间</span><strong>{{ hhmm(line.first_time) }}</strong></div>
          <div class="info-row"><span>末班时间</span><strong>{{ hhmm(line.last_time) }}</strong></div>
          <div class="info-row"><span>换乘站</span><strong>{{ transferCount }} 个</strong></div>
          <el-divider />
          <el-button type="primary" class="back-btn" @click="router.push('/query')">去查换乘路线</el-button>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getLineDetail } from '../api/metro'

const route = useRoute()
const router = useRouter()

const line = ref(null)
const stations = ref([])
const loading = ref(false)

const transferCount = computed(
  () => stations.value.filter((s) => s.transfer_lines && s.transfer_lines.length > 0).length
)

// 浅色线路（如 11 号线黄）上白字看不清，按亮度自动选字色
function tagTextColor(color) {
  const hex = String(color || '').replace('#', '')
  if (hex.length !== 6) return '#fff'
  const r = parseInt(hex.slice(0, 2), 16)
  const g = parseInt(hex.slice(2, 4), 16)
  const b = parseInt(hex.slice(4, 6), 16)
  return 0.299 * r + 0.587 * g + 0.114 * b > 170 ? '#1f2937' : '#fff'
}

function hhmm(value) {
  return value ? String(value).slice(0, 5) : '—'
}

async function load(id) {
  loading.value = true
  try {
    const { data } = await getLineDetail(id)
    line.value = data
    stations.value = data.stations || []
  } catch {
    line.value = null
    stations.value = []
  } finally {
    loading.value = false
  }
}

onMounted(() => load(route.params.id))
watch(() => route.params.id, (id) => id && load(id))

</script>

<style scoped>
.line-hero { flex-shrink: 0; display: flex; align-items: center; gap: 18px; padding: 22px 24px; margin-bottom: 20px; }
.line-color { width: 8px; height: 52px; border-radius: 999px; }
.line-head-info { flex: 1; }
.line-title { display: flex; align-items: center; gap: 12px; }
.line-title .name { font-size: 24px; font-weight: 800; }
.line-sub { color: var(--muted); font-size: 12px; margin-top: 6px; }
.detail-grid { flex: 1; min-height: 0; display: grid; grid-template-columns: minmax(0, 1fr) 320px; gap: 20px; align-items: stretch; }
.station-card, .side-card { padding: 22px; min-height: 0; display: flex; flex-direction: column; }
.card-title { font-weight: 700; margin-bottom: 18px; }
.station-list {
  list-style: none;
  margin: 0;
  padding: 0 4px 0 0;
  flex: 1;
  min-height: 0;
  overflow-y: auto;
}
.station-item {
  position: relative;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  padding: 11px 0 11px 24px;
  font-size: 14px;
}
/* 圆点之间的竖线 */
.station-item::before {
  content: '';
  position: absolute;
  left: 5px;
  top: 0;
  bottom: 0;
  width: 2px;
  background: #e5e7eb;
}
.station-item:first-child::before { top: 50%; }
.station-item:last-child::before { bottom: 50%; }
/* 圆点垂直居中，站名在圆点正右侧 */
.station-dot {
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 12px;
  height: 12px;
  border-radius: 50%;
}
.station-name { font-size: 14px; }
.info-row { display: flex; justify-content: space-between; padding: 9px 0; font-size: 13px; color: var(--muted); }
.info-row strong { color: var(--text); }
.back-btn { width: 100%; }
.empty-card { flex: 1; padding: 40px; display: flex; flex-direction: column; justify-content: center; }
.empty-actions { text-align: center; margin-top: 8px; }
@media (max-width: 900px) { .detail-grid { flex: none; grid-template-columns: 1fr; } .station-list { max-height: 520px; } }
</style>
