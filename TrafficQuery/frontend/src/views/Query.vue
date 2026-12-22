<template>
  <div class="query-page">
    <div class="query-grid">
      <div class="form-card card">
        <div class="form-title">查询条件</div>
        <el-form label-position="top">
          <el-form-item label="起点站">
            <el-select
              v-model="from"
              filterable
              placeholder="请选择起点"
              size="large"
              :disabled="!hasStations"
              no-data-text="暂无站点数据"
            >
              <el-option v-for="s in stations" :key="s" :label="s" :value="s" />
            </el-select>
          </el-form-item>
          <div class="swap-line">
            <el-button circle size="small" :disabled="!hasStations" @click="swap">
              <el-icon><Switch /></el-icon>
            </el-button>
          </div>
          <el-form-item label="终点站">
            <el-select
              v-model="to"
              filterable
              placeholder="请选择终点"
              size="large"
              :disabled="!hasStations"
              no-data-text="暂无站点数据"
            >
              <el-option v-for="s in stations" :key="s" :label="s" :value="s" />
            </el-select>
          </el-form-item>

          <div class="option-row">
            <el-form-item label="最多换乘">
              <el-select v-model="maxTransfers" size="default" style="width: 100%">
                <el-option v-for="opt in transferOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
              </el-select>
            </el-form-item>
            <el-form-item label="排序依据">
              <el-select v-model="sortBy" size="default" style="width: 100%">
                <el-option label="总时间" value="minutes" />
                <el-option label="总站数" value="stops" />
                <el-option label="换乘次数" value="transfers" />
              </el-select>
            </el-form-item>
          </div>

          <el-button
            type="primary"
            size="large"
            class="search-btn"
            :loading="loading"
            :disabled="!hasStations"
            @click="search"
          >
            <el-icon><Search /></el-icon> 查询路线
          </el-button>
        </el-form>

        <div class="tips">
          <div class="tip-title">查询说明</div>
          <p>· 直达：同线路同方向，起点站序小于终点站序</p>
          <p>· 换乘：A 线到换乘站，换乘 B 线到终点</p>
          <p>· 出站换乘会显示步行分钟数</p>
        </div>
      </div>

      <div class="result-area" v-loading="loading">
        <div v-if="!searched" class="empty card">
          <el-icon class="empty-icon"><Search /></el-icon>
          <h3>选择起点和终点后开始查询</h3>
          <p>结果会按“总时间 / 总站数 / 换乘次数”排序</p>
        </div>

        <div v-else-if="plans.length === 0" class="empty card">
          <el-empty description="暂无换乘方案" />
          <p class="empty-hint">{{ emptyHint }}</p>
        </div>

        <template v-else>
          <div class="result-head">
            <span>共 {{ plans.length }} 个方案</span>
            <span class="muted">{{ from }} → {{ to }}</span>
          </div>

          <div v-for="(plan, index) in plans" :key="index" class="plan-card card">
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
              <el-button text type="primary" @click="collect(plan)">收藏方案</el-button>
            </div>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { addFavoritePlan, getStations, planJourney } from '../api/metro'

const route = useRoute()

const stations = ref([])
const hasStations = computed(() => stations.value.length > 0)

const from = ref('')
const to = ref('')
const maxTransfers = ref('all')
const sortBy = ref('minutes')

const loading = ref(false)
const searched = ref(false)
const plans = ref([])
const emptyHint = ref('')
// 当前结果的起终点 id，收藏方案时一起提交
const resultIds = ref({ from: null, to: null })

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

onMounted(async () => {
  from.value = String(route.query.from || '')
  to.value = String(route.query.to || '')
  try {
    const { data } = await getStations()
    stations.value = (data || []).map((item) => item.station_name)
  } catch {
    // 错误提示由 axios 拦截器统一处理
  }
})

function swap() {
  const tmp = from.value
  from.value = to.value
  to.value = tmp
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
.query-grid { display: grid; grid-template-columns: 340px 1fr; gap: 20px; align-items: start; }
.form-card { padding: 22px; }
.form-title { font-weight: 700; margin-bottom: 14px; }
.swap-line { display: flex; justify-content: center; margin: -6px 0 10px; }
.option-row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.search-btn { width: 100%; }
.tips { margin-top: 20px; padding-top: 16px; border-top: 1px dashed var(--border); }
.tip-title { font-size: 13px; font-weight: 600; margin-bottom: 8px; }
.tips p { margin: 0 0 6px; color: var(--muted); font-size: 12px; line-height: 1.6; }
.result-area { min-height: 300px; }
.empty { padding: 70px 20px; text-align: center; }
.empty-icon { font-size: 44px; color: #c7d2fe; }
.empty h3 { margin: 14px 0 6px; font-size: 16px; }
.empty p { margin: 0; color: var(--muted); font-size: 13px; }
.empty-hint { margin-top: 10px; }
.result-head { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 12px; }
.plan-card { padding: 20px 22px; margin-bottom: 14px; }
.plan-head { display: flex; align-items: center; gap: 12px; margin-bottom: 16px; }
.plan-meta { color: var(--muted); font-size: 12px; }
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
.plan-actions { display: flex; justify-content: flex-end; margin-top: 14px; border-top: 1px dashed var(--border); padding-top: 10px; }
@media (max-width: 900px) { .query-grid { grid-template-columns: 1fr; } }
</style>
