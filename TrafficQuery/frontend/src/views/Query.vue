<template>
  <div class="query-page page-fill">
    <!-- ① 查询条件：一行放在最顶端 -->
    <div class="card query-bar">
      <div class="field">
        <span class="field-label">起点站</span>
        <el-select v-model="from" filterable placeholder="请选择起点" :disabled="!hasStations" no-data-text="暂无站点数据">
          <el-option v-for="s in stations" :key="s" :label="s" :value="s" />
        </el-select>
      </div>

      <el-button circle class="swap-btn" :disabled="!hasStations" @click="swap">
        <el-icon><Switch /></el-icon>
      </el-button>

      <div class="field">
        <span class="field-label">终点站</span>
        <el-select v-model="to" filterable placeholder="请选择终点" :disabled="!hasStations" no-data-text="暂无站点数据">
          <el-option v-for="s in stations" :key="s" :label="s" :value="s" />
        </el-select>
      </div>

      <div class="field field-sm">
        <span class="field-label">最多换乘</span>
        <el-select v-model="maxTransfers">
          <el-option v-for="opt in transferOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
        </el-select>
      </div>

      <div class="field field-sm">
        <span class="field-label">排序依据</span>
        <el-select v-model="sortBy">
          <el-option label="总时间" value="minutes" />
          <el-option label="总站数" value="stops" />
          <el-option label="换乘次数" value="transfers" />
        </el-select>
      </div>

      <el-button type="primary" class="search-btn" :loading="loading" :disabled="!hasStations" @click="search">
        <el-icon><Search /></el-icon> 查询路线
      </el-button>
      <el-button class="reset-btn" @click="resetQuery">
        <el-icon><RefreshLeft /></el-icon> 重置
      </el-button>
    </div>

    <!-- ② 方案列表（左） + ③ 地铁线路图（右） -->
    <div class="query-body">
      <div class="plans-pane card" v-loading="loading">
        <div v-if="!searched" class="empty">
          <el-icon class="empty-icon"><Search /></el-icon>
          <h3>选择起点和终点后开始查询</h3>
          <p>结果会按“总时间 / 总站数 / 换乘次数”排序</p>
        </div>

        <div v-else-if="plans.length === 0" class="empty">
          <el-empty description="暂无换乘方案" />
          <p class="empty-hint">{{ emptyHint }}</p>
        </div>

        <template v-else>
          <div class="result-head">
            <span>共 {{ plans.length }} 个方案</span>
            <span class="muted">{{ from }} → {{ to }}</span>
          </div>

          <div
            v-for="(plan, index) in pagedPlans"
            :key="index"
            class="plan-card"
            :class="{ active: activePlan === plan }"
            @click="selectPlan(plan)"
          >
            <div class="plan-head">
              <el-tag :type="tagType(plan.transfers)" effect="light">{{ plan.type }}</el-tag>
              <span class="plan-meta">
                {{ plan.total_stops }} 站 · 约 {{ plan.minutes }} 分钟 · 换乘 {{ plan.transfers }} 次
              </span>
            </div>

            <div class="segments">
              <template v-for="(seg, i) in plan.segments" :key="i">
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
              <el-button text type="primary" @click.stop="collect(plan)">收藏方案</el-button>
            </div>
          </div>

          <div class="pager" v-if="plans.length > pageSize">
            <el-pagination
              v-model:current-page="planPage"
              :page-size="pageSize"
              :total="plans.length"
              layout="prev, pager, next"
              background
            />
          </div>
        </template>
      </div>

      <div class="map-pane card">
        <MetroMap ref="mapRef" :network="network" :active-plan="activePlan" />
      </div>
    </div>
  </div>
</template>

<script setup>
defineOptions({ name: 'QueryPage' })

import { computed, onActivated, onMounted, ref } from 'vue'

import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import MetroMap from '../components/MetroMap.vue'
import { addFavoritePlan, getNetwork, getStations, planJourney } from '../api/metro'

const route = useRoute()
const router = useRouter()
const mapRef = ref(null)

const stations = ref([])
const network = ref(null)
const hasStations = computed(() => stations.value.length > 0)

const from = ref('')
const to = ref('')
const maxTransfers = ref('all')
const sortBy = ref('minutes')

const loading = ref(false)
const searched = ref(false)
const plans = ref([])
const emptyHint = ref('')
const activePlan = ref(null)
const resultIds = ref({ from: null, to: null })

// 方案分页：一页 4 条，避免页面被拉长
const pageSize = 4
const planPage = ref(1)
const pagedPlans = computed(() => {
  const start = (planPage.value - 1) * pageSize
  return plans.value.slice(start, start + pageSize)
})

const transferOptions = [
  { label: '不限', value: 'all' },
  { label: '直达（不换乘）', value: 0 },
  { label: '最多 1 次换乘', value: 1 },
  { label: '最多 2 次换乘', value: 2 },
  { label: '最多 3 次换乘', value: 3 },
]

function tagType(transfers) {
  if (transfers === 0) return 'success'
  if (transfers === 1) return 'warning'
  return 'danger'
}

async function loadMapData() {
  try {
    const [stationRes, networkRes] = await Promise.all([getStations(), getNetwork()])
    stations.value = (stationRes.data || []).map((item) => item.station_name)
    network.value = networkRes.data
  } catch {
    // 错误提示由 axios 拦截器统一处理
  }
}

onMounted(() => {
  from.value = String(route.query.from || '')
  to.value = String(route.query.to || '')
})

// QueryPage 被 keep-alive 缓存，切回线路查询时重新拉取线网，避免后台新增/修改线路后地图仍是旧数据
onActivated(() => {
  loadMapData()
})

function resetQuery() {
  from.value = ''
  to.value = ''
  maxTransfers.value = 'all'
  sortBy.value = 'minutes'
  searched.value = false
  plans.value = []
  activePlan.value = null
  planPage.value = 1
  emptyHint.value = ''
  resultIds.value = { from: null, to: null }
  mapRef.value?.resetView()
  // 把地址栏里带的查询参数也清掉
  if (route.query.from || route.query.to) router.replace({ name: 'query' })
}

function swap() {
  const tmp = from.value
  from.value = to.value
  to.value = tmp
}

function selectPlan(plan) {
  activePlan.value = plan
}

async function search() {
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

  loading.value = true
  searched.value = true
  plans.value = []
  activePlan.value = null
  planPage.value = 1
  emptyHint.value = ''

  try {
    const payload = {
      from_station: from.value,
      to_station: to.value,
      sort_by: sortBy.value,
    }
    // 用户没选“最多换乘”就不传，后端返回全部可行方案
    if (maxTransfers.value !== 'all') payload.max_transfers = maxTransfers.value

    const { data } = await planJourney(payload)
    plans.value = data.plans || []
    resultIds.value = { from: data.from_station_id, to: data.to_station_id }
    activePlan.value = plans.value[0] || null
    if (plans.value.length === 0) {
      emptyHint.value =
        maxTransfers.value === 0
          ? '两站之间没有直达线路，可把“最多换乘”调成“不限”后再试'
          : '当前线路网络下两站之间不可达'
    }
  } catch {
    emptyHint.value = '查询失败，请稍后重试'
  } finally {
    loading.value = false
  }
}

async function collect(plan) {
  if (!resultIds.value.from || !resultIds.value.to) return
  try {
    await addFavoritePlan({
      from_station_id: resultIds.value.from,
      to_station_id: resultIds.value.to,
      type: plan.type,
      total_stops: plan.total_stops,
      minutes: plan.minutes,
      transfers: plan.transfers,
      segments: plan.segments,
    })
    ElMessage.success('已收藏该方案')
  } catch {
    // 错误提示由 axios 拦截器统一处理
  }
}
</script>

<style scoped>
.query-page { min-height: 620px; }
.query-bar {
  flex-shrink: 0;
  display: flex;
  align-items: flex-end;
  gap: 12px;
  padding: 16px 18px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}
.field { display: flex; flex-direction: column; gap: 6px; flex: 1 1 200px; min-width: 180px; }
.field-sm { flex: 0 0 150px; min-width: 130px; }
.field-label { font-size: 12px; color: var(--muted); }
.swap-btn { margin-bottom: 1px; }
.search-btn { height: 32px; margin-left: 4px; }
.reset-btn { height: 32px; }

.query-body { flex: 1; min-height: 0; display: grid; grid-template-columns: 400px minmax(0, 1fr); gap: 16px; align-items: stretch; }
.plans-pane { padding: 16px 18px; height: auto; min-height: 0; overflow-y: auto; }
.map-pane { padding: 10px 12px; height: auto; min-height: 0; display: flex; }

.empty { padding: 40px 10px; text-align: center; }
.empty-icon { font-size: 40px; color: #c7d2fe; }
.empty h3 { margin: 12px 0 6px; font-size: 15px; }
.empty p { margin: 0; color: var(--muted); font-size: 13px; }
.empty-hint { margin-top: 8px; }

.result-head { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 10px; }
.plan-card {
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px 16px;
  margin-bottom: 12px;
  cursor: pointer;
  transition: 0.15s;
}
.plan-card:hover { border-color: #bfdbfe; }
.plan-card.active { border-color: var(--primary); box-shadow: 0 0 0 2px rgba(22, 119, 255, 0.12); background: #f8fbff; }
.plan-head { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.plan-meta { color: var(--muted); font-size: 12px; }
.segments { display: flex; flex-direction: column; gap: 8px; }
.segment { display: flex; align-items: center; gap: 8px; padding: 8px 10px; background: #f8fafc; border-radius: 9px; }
.dot { width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0; }
.segment .line-name { font-weight: 700; font-size: 13px; min-width: 52px; }
.seg-text { font-size: 13px; color: #374151; }
.seg-stops { margin-left: auto; color: var(--muted); font-size: 12px; }
.transfer {
  display: flex; align-items: center; gap: 8px; padding: 6px 10px;
  color: #b45309; background: #fffbeb; border: 1px dashed #fcd34d;
  border-radius: 8px; font-size: 12px;
}
.plan-actions { display: flex; justify-content: flex-end; margin-top: 8px; }
.pager { display: flex; justify-content: center; padding: 6px 0 2px; }

@media (max-width: 1100px) {
  .query-page { min-height: 0; }
  .query-body { flex: none; grid-template-columns: 1fr; }
  .plans-pane { min-height: 420px; max-height: 70vh; }
  .map-pane { min-height: 480px; }
}
</style>
