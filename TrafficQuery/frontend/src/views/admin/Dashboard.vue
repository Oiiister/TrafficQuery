<template>
  <div class="page-fill" v-loading="loading">
    <div class="dashboard-head">
      <div>
        <h2>数据概览</h2>
        <p>查看当前线路、站点、用户和查询情况</p>
      </div>
      <el-button :loading="loading" @click="load">刷新</el-button>
    </div>

    <div class="stat-grid">
      <div class="stat-card card">
        <div class="stat-icon blue"><el-icon><Guide /></el-icon></div>
        <div>
          <strong>{{ overview.line_count }}</strong>
          <span>线路总数</span>
        </div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon green"><el-icon><Location /></el-icon></div>
        <div>
          <strong>{{ overview.station_count }}</strong>
          <span>站点总数</span>
          <small>启用 {{ overview.active_station_count }} · 停用 {{ overview.disabled_station_count }}</small>
        </div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon purple"><el-icon><User /></el-icon></div>
        <div>
          <strong>{{ overview.user_count }}</strong>
          <span>注册用户</span>
        </div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon orange"><el-icon><TrendCharts /></el-icon></div>
        <div>
          <strong>{{ overview.today_query_count }}</strong>
          <span>今日查询</span>
        </div>
      </div>
    </div>

    <div ref="chartGridRef" class="chart-grid">
      <div class="card chart-card">
        <div class="chart-title">各线路站点数</div>
        <div ref="lineChartRef" class="chart" v-show="overview.line_stations.length"></div>
        <el-empty v-if="!overview.line_stations.length" description="暂无线路数据" :image-size="72" />
      </div>
      <div class="card chart-card">
        <div class="chart-title">近 7 天查询趋势</div>
        <div ref="trendChartRef" class="chart"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { nextTick, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import * as echarts from 'echarts/core'
import { BarChart, LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { getAdminOverview } from '../../api/metro'

echarts.use([BarChart, LineChart, GridComponent, TooltipComponent, CanvasRenderer])

const loading = ref(false)
const overview = reactive({
  line_count: 0,
  station_count: 0,
  active_station_count: 0,
  disabled_station_count: 0,
  user_count: 0,
  today_query_count: 0,
  line_stations: [],
  query_trend: [],
})

const lineChartRef = ref(null)
const trendChartRef = ref(null)
const chartGridRef = ref(null)
let lineChart = null
let trendChart = null
let chartResizeObserver = null

function renderCharts() {
  if (!lineChart && lineChartRef.value) {
    lineChart = echarts.init(lineChartRef.value)
  }
  if (!trendChart && trendChartRef.value) {
    trendChart = echarts.init(trendChartRef.value)
  }

  if (lineChart) {
    lineChart.setOption(
      {
        tooltip: { trigger: 'axis' },
        grid: { left: 20, right: 20, top: 28, bottom: 20, containLabel: true },
        xAxis: {
          type: 'category',
          data: overview.line_stations.map((item) => item.line_name),
          axisTick: { show: false },
          axisLine: { lineStyle: { color: '#e5e7eb' } },
          axisLabel: { color: '#6b7280' },
        },
        yAxis: {
          type: 'value',
          minInterval: 1,
          axisLabel: { color: '#6b7280' },
          splitLine: { lineStyle: { color: '#f1f5f9' } },
        },
        series: [
          {
            name: '站点数',
            type: 'bar',
            barMaxWidth: 42,
            data: overview.line_stations.map((item) => ({
              value: item.station_count,
              itemStyle: { color: item.color || '#1677ff', borderRadius: [6, 6, 0, 0] },
            })),
            label: { show: true, position: 'top', color: '#374151' },
          },
        ],
      },
      true,
    )
    lineChart.resize()
  }

  if (trendChart) {
    const trend = overview.query_trend || []
    trendChart.setOption(
      {
        tooltip: { trigger: 'axis' },
        grid: { left: 20, right: 20, top: 28, bottom: 20, containLabel: true },
        xAxis: {
          type: 'category',
          boundaryGap: false,
          data: trend.map((item) => item.date.slice(5)),
          axisTick: { show: false },
          axisLine: { lineStyle: { color: '#e5e7eb' } },
          axisLabel: { color: '#6b7280' },
        },
        yAxis: {
          type: 'value',
          minInterval: 1,
          axisLabel: { color: '#6b7280' },
          splitLine: { lineStyle: { color: '#f1f5f9' } },
        },
        series: [
          {
            name: '查询次数',
            type: 'line',
            smooth: true,
            symbol: 'circle',
            symbolSize: 7,
            data: trend.map((item) => item.count),
            lineStyle: { width: 3, color: '#1677ff' },
            itemStyle: { color: '#1677ff' },
            areaStyle: { color: 'rgba(22, 119, 255, 0.12)' },
          },
        ],
      },
      true,
    )
    trendChart.resize()
  }
}

async function load() {
  loading.value = true
  try {
    const { data } = await getAdminOverview()
    Object.assign(overview, data)
    await nextTick()
    renderCharts()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    loading.value = false
  }
}

function resizeCharts() {
  lineChart?.resize()
  trendChart?.resize()
}

onMounted(async () => {
  await load()
  window.addEventListener('resize', resizeCharts)
  if (window.ResizeObserver && chartGridRef.value) {
    chartResizeObserver = new ResizeObserver(resizeCharts)
    chartResizeObserver.observe(chartGridRef.value)
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resizeCharts)
  chartResizeObserver?.disconnect()
  lineChart?.dispose()
  trendChart?.dispose()
})
</script>

<style scoped>
.dashboard-head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}
.dashboard-head h2 { margin: 0 0 6px; font-size: 22px; }
.dashboard-head p { margin: 0; color: var(--muted); font-size: 13px; }
.stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 18px; }
.stat-card { padding: 20px; display: flex; align-items: center; gap: 14px; }
.stat-icon { width: 44px; height: 44px; border-radius: 12px; display: grid; place-items: center; font-size: 20px; flex-shrink: 0; }
.stat-icon.blue { background: #e8f1ff; color: #1677ff; }
.stat-icon.green { background: #e7f8ef; color: #16a34a; }
.stat-icon.purple { background: #f3e8ff; color: #7c3aed; }
.stat-icon.orange { background: #fff4e5; color: #d97706; }
.stat-card strong { display: block; font-size: 24px; }
.stat-card span { color: var(--muted); font-size: 12px; }
.stat-card small { display: block; margin-top: 3px; color: #9ca3af; font-size: 11px; }
.chart-grid { flex: 1; min-height: 380px; display: grid; grid-template-columns: 1.4fr 1fr; gap: 16px; }
.chart-card { padding: 18px 20px; min-height: 0; display: flex; flex-direction: column; }
.chart-title { font-weight: 700; margin-bottom: 8px; }
.chart { width: 100%; flex: 1; min-height: 280px; }
@media (max-width: 1100px) {
  .stat-grid { grid-template-columns: repeat(2, 1fr); }
  .chart-grid { grid-template-columns: 1fr; }
}
@media (max-width: 640px) {
  .stat-grid { grid-template-columns: 1fr; }
}
</style>
