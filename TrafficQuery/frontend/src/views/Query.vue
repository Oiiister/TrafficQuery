<template>
  <div class="query-page">
    <div class="page-head">
      <div>
        <h2>线路查询</h2>
        <p>输入起点和终点，支持直达、一次换乘、两次换乘</p>
      </div>
      <el-tag effect="plain" type="info">当前为前端演示数据</el-tag>
    </div>

    <div class="query-grid">
      <div class="form-card card">
        <div class="form-title">查询条件</div>
        <el-form label-position="top">
          <el-form-item label="起点站">
            <el-select v-model="from" filterable placeholder="请选择起点" size="large">
              <el-option v-for="s in allStations" :key="s" :label="s" :value="s" />
            </el-select>
          </el-form-item>
          <div class="swap-line">
            <el-button circle size="small" @click="swap"><el-icon><Switch /></el-icon></el-button>
          </div>
          <el-form-item label="终点站">
            <el-select v-model="to" filterable placeholder="请选择终点" size="large">
              <el-option v-for="s in allStations" :key="s" :label="s" :value="s" />
            </el-select>
          </el-form-item>
          <el-button type="primary" size="large" class="search-btn" :loading="loading" @click="search">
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

        <template v-else>
          <div class="result-head">
            <span>共 {{ plans.length }} 个方案</span>
            <span class="muted">{{ from }} → {{ to }}</span>
          </div>

          <div v-for="plan in plans" :key="plan.id" class="plan-card card">
            <div class="plan-head">
              <el-tag :type="plan.tagType" effect="light">{{ plan.type }}</el-tag>
              <span class="plan-meta">{{ plan.totalStops }} 站 · 约 {{ plan.minutes }} 分钟 · 换乘 {{ plan.transfers }} 次</span>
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
              <el-button text type="primary" @click="viewDetail(plan)">查看线路详情</el-button>
              <el-button text @click="collect(plan)">收藏方案</el-button>
            </div>
          </div>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { allStations } from '../data/metro'

const route = useRoute()
const router = useRouter()
const from = ref('')
const to = ref('')
const loading = ref(false)
const searched = ref(false)
const plans = ref([])

const mockPlans = [
  {
    id: 1,
    type: '直达',
    tagType: 'success',
    totalStops: 6,
    minutes: 12,
    transfers: 0,
    segments: [{ line: '2号线', color: '#F17CB0', from: '循礼门', to: '中南路', stops: 6 }],
  },
  {
    id: 2,
    type: '一次换乘',
    tagType: 'warning',
    totalStops: 9,
    minutes: 22,
    transfers: 1,
    segments: [
      { line: '2号线', color: '#F17CB0', from: '汉口火车站', to: '螃蟹岬', stops: 7 },
      { transfer: '同站换乘', walk: 3 },
      { line: '7号线', color: '#F2994A', from: '螃蟹岬', to: '武昌火车站', stops: 2 },
    ],
  },
  {
    id: 3,
    type: '出站换乘',
    tagType: 'danger',
    totalStops: 5,
    minutes: 28,
    transfers: 1,
    segments: [
      { line: '11号线', color: '#8E44AD', from: '光谷火车站', to: '紫阳湖', stops: 5 },
      { transfer: '出站虚拟换乘', walk: 8 },
      { line: '5号线', color: '#00A0A0', from: '复兴路', to: '司门口黄鹤楼', stops: 2 },
    ],
  },
]

onMounted(() => {
  from.value = String(route.query.from || '')
  to.value = String(route.query.to || '')
  if (from.value && to.value) search()
})

function swap() {
  const tmp = from.value
  from.value = to.value
  to.value = tmp
}

function search() {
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
  setTimeout(() => {
    plans.value = mockPlans
    loading.value = false
  }, 500)
}

function viewDetail(plan) {
  const line = plan.segments.find((seg) => seg.line)
  const lineId = line?.line?.startsWith('2') ? 2 : line?.line?.startsWith('4') ? 4 : 2
  router.push('/lines/' + lineId)
}

function collect() {
  ElMessage.success('收藏功能待接入后端')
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
