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

      <div class="result-area">
        <div v-if="!searched" class="empty card">
          <el-icon class="empty-icon"><Search /></el-icon>
          <h3>选择起点和终点后开始查询</h3>
          <p>结果会按“换乘次数 → 总站数 → 预计时间”排序</p>
        </div>

        <div v-else-if="plans.length === 0" class="empty card">
          <el-empty description="暂无查询结果" />
          <p class="empty-hint">{{ emptyHint }}</p>
        </div>

        <template v-else>
          <div class="result-head">
            <span>共 {{ plans.length }} 个方案</span>
            <span class="muted">{{ from }} → {{ to }}</span>
          </div>

          <div v-for="plan in plans" :key="plan.id" class="plan-card card">
            <div class="plan-head">
              <el-tag :type="plan.tagType" effect="light">{{ plan.type }}</el-tag>
              <span class="plan-meta">
                {{ plan.totalStops }} 站 · 约 {{ plan.minutes }} 分钟 · 换乘 {{ plan.transfers }} 次
              </span>
            </div>

            <div class="segments">
              <template v-for="(seg, index) in plan.segments" :key="index">
                <div v-if="seg.line" class="segment">
                  <span class="dot" :style="{ background: seg.color }"></span>
                  <span class="line-name" :style="{ color: seg.color }">{{ seg.line }}</span>
                  <span class="seg-text">{{ seg.from }} → {{ seg.to }}</span>
                  <span class="seg-stops">{{ seg.stops }} 站</span>
                </div>
                <div v-else class="transfer">
                  <el-icon><Switch /></el-icon>
                  <span>{{ seg.transfer }}<template v-if="seg.walk"> · 步行约 {{ seg.walk }} 分钟</template></span>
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
import { getStations } from '../api/metro'

const route = useRoute()

// 站点来自后端；方案需等 journey 接口接入
const stations = ref([])
const hasStations = computed(() => stations.value.length > 0)

const from = ref('')
const to = ref('')
const loading = ref(false)
const searched = ref(false)
const plans = ref([])
const emptyHint = ref('')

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

function search() {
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
  emptyHint.value = '路线查询接口尚未接入'
  loading.value = false
}

function collect() {
  ElMessage.info('收藏功能待接入后端')
}
</script>

<style scoped>
.query-grid { display: grid; grid-template-columns: 340px 1fr; gap: 20px; align-items: start; }
.form-card { padding: 22px; }
.form-title { font-weight: 700; margin-bottom: 14px; }
.swap-line { display: flex; justify-content: center; margin: -6px 0 10px; }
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
