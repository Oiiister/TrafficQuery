<template>
  <div class="home page-fill">
    <!--section class="hero"-->
      <div class="quick-card card">
        <div class="quick-title">快速查询</div>
        <div class="quick-row">
          <el-select
            v-model="from"
            filterable
            placeholder="起点站"
            size="large"
            :disabled="!hasStations"
            no-data-text="暂无站点数据"
          >
            <el-option v-for="s in stations" :key="s" :label="s" :value="s" />
          </el-select>
          <el-button circle class="swap" :disabled="!hasStations" @click="swap">
            <el-icon><Switch /></el-icon>
          </el-button>
          <el-select
            v-model="to"
            filterable
            placeholder="终点站"
            size="large"
            :disabled="!hasStations"
            no-data-text="暂无站点数据"
          >
            <el-option v-for="s in stations" :key="s" :label="s" :value="s" />
          </el-select>
        </div>
        <el-button type="primary" size="large" class="quick-btn" :disabled="!hasStations" @click="goQuery">
          <el-icon><Search /></el-icon> 查询路线
        </el-button>
      </div>
    <!--/section-->



    <section class="section">
      <div class="page-head">
        <div>
          <h2>线路概览</h2>
        </div>
      </div>
      <div v-if="lines.length" class="line-grid">
        <div
          v-for="line in lines"
          :key="line.line_id"
          class="line-card card"
          @click="router.push('/lines/' + line.line_id)"
        >
          <div class="line-bar" :style="{ background: line.color || '#1677ff' }"></div>
          <div class="line-body">
            <div class="line-top">
              <span class="line-name">{{ line.line_name }}</span>
              <el-tag
                size="small"
                :color="line.color || '#1677ff'"
                effect="dark"
                :style="{ border: 'none', color: tagTextColor(line.color) }"
              >
                {{ line.station_count }} 站
              </el-tag>
            </div>
            <div class="line-meta">
              首班 {{ hhmm(line.first_time) }} · 末班 {{ hhmm(line.last_time) }}
            </div>
            <div class="line-route">
              <span>{{ line.start_station || '—' }}</span>
              <span class="route-arrow">⇄</span>
              <span>{{ line.end_station || '—' }}</span>
            </div>
          </div>
        </div>
      </div>

      <div v-else class="card empty-block">
        <el-empty description="暂无线路数据" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getLines, getStations } from '../api/metro'

const router = useRouter()

const lines = ref([])
const stations = ref([])
const hasStations = computed(() => stations.value.length > 0)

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

async function load() {
  try {
    const [lineRes, stationRes] = await Promise.all([getLines(), getStations()])
    lines.value = lineRes.data || []
    stations.value = (stationRes.data || []).map((item) => item.station_name)
  } catch {
    // 错误提示由 axios 拦截器统一处理
  }
}

onMounted(load)

const from = ref('')
const to = ref('')

function swap() {
  const tmp = from.value
  from.value = to.value
  to.value = tmp
}

function goQuery() {
  if (!hasStations.value) {
    ElMessage.info('暂无站点数据')
    return
  }
  if (!from.value || !to.value) {
    ElMessage.warning('请选择起点和终点')
    return
  }
  if (from.value === to.value) {
    ElMessage.warning('起点和终点不能相同')
    return
  }
  router.push({ name: 'query', query: { from: from.value, to: to.value } })
}
</script>

<style scoped>
.hero {
  display: grid;
  grid-template-columns: 1.2fr 460px;
  gap: 28px;
  align-items: stretch;
  padding: 34px;
  border-radius: 20px;
  background: linear-gradient(120deg, #0f172a 0%, #173a6b 50%, #1677ff 100%);
  color: #fff;
  box-shadow: 0 20px 50px rgba(15, 23, 42, 0.18);
}
.hero-pill {
  display: inline-block;
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 12px;
  letter-spacing: 0.08em;
  margin-bottom: 18px;
}
.hero-copy h1 { font-size: 40px; margin: 0 0 14px; line-height: 1.2; }
.hero-copy p { margin: 0; max-width: 560px; color: rgba(255, 255, 255, 0.78); line-height: 1.8; }
.quick-card { background: #fff; color: var(--text); padding: 24px; align-self: stretch; width: 100%; }
.quick-title { font-weight: 700; margin-bottom: 16px; }
.quick-row { display: flex; align-items: center; gap: 8px; }
.quick-row .el-select { flex: 1; }
.swap { flex-shrink: 0; }
.quick-btn { width: 100%; margin-top: 16px; }
.quick-hint { margin-top: 12px; font-size: 12px; color: var(--muted); text-align: center; }
.section { flex: 1; min-height: 0; margin-top: 30px; display: flex; flex-direction: column; }
.features { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.feature { padding: 22px; }
.feature-icon {
  width: 42px; height: 42px; border-radius: 12px;
  display: grid; place-items: center; font-size: 20px; margin-bottom: 14px;
}
.feature-icon.blue { background: #e8f1ff; color: #1677ff; }
.feature-icon.purple { background: #f3e8ff; color: #7c3aed; }
.feature-icon.green { background: #e7f8ef; color: #16a34a; }
.feature h3 { margin: 0 0 8px; font-size: 16px; }
.feature p { margin: 0; color: var(--muted); font-size: 13px; line-height: 1.7; }
.line-grid { flex: 1; min-height: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); grid-auto-rows: minmax(130px, max-content); align-content: start; gap: 16px; }
.line-card { display: flex; overflow: hidden; cursor: pointer; transition: 0.2s; }
.line-card:hover { transform: translateY(-3px); box-shadow: 0 16px 36px rgba(15, 23, 42, 0.12); }
.line-bar { width: 6px; flex-shrink: 0; }
.line-body { padding: 16px; flex: 1; min-width: 0; }
.line-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.line-name { font-weight: 700; font-size: 16px; }
.line-meta { color: var(--muted); font-size: 12px; margin-top: 8px; }
.line-route {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 10px;
  color: #4b5563;
  font-size: 13px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.route-arrow { color: #9ca3af; font-size: 13px; }
.empty-block { flex: 1; display: grid; place-items: center; padding: 20px; }
@media (max-width: 1000px) {
  .hero { grid-template-columns: 1fr; }
  .features { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .features { grid-template-columns: 1fr; }
  .hero-copy h1 { font-size: 30px; }
}
</style>
