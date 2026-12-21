<template>
  <div>
    <div class="stat-grid">
      <div class="stat-card card">
        <div class="stat-icon blue"><el-icon><Guide /></el-icon></div>
        <div><strong>7</strong><span>线路总数</span></div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon green"><el-icon><Location /></el-icon></div>
        <div><strong>150+</strong><span>站点总数</span></div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon purple"><el-icon><User /></el-icon></div>
        <div><strong>26</strong><span>注册用户</span></div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon orange"><el-icon><TrendCharts /></el-icon></div>
        <div><strong>318</strong><span>今日查询</span></div>
      </div>
    </div>

    <div class="chart-grid">
      <div class="card chart-card">
        <div class="chart-title">各线路站点数</div>
        <div ref="barRef" class="chart"></div>
      </div>
      <div class="card chart-card">
        <div class="chart-title">方案类型占比</div>
        <div ref="pieRef" class="chart"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import * as echarts from 'echarts'

const barRef = ref()
const pieRef = ref()
let barChart
let pieChart

function resize() {
  barChart?.resize()
  pieChart?.resize()
}

onMounted(() => {
  barChart = echarts.init(barRef.value)
  barChart.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 16, top: 24, bottom: 28 },
    xAxis: { type: 'category', data: ['1号线', '2号线', '3号线', '4号线', '6号线', '7号线', '8号线'] },
    yAxis: { type: 'value' },
    series: [{
      type: 'bar',
      data: [31, 38, 24, 32, 22, 24, 22],
      barWidth: 22,
      itemStyle: { color: '#1677ff', borderRadius: [6, 6, 0, 0] },
    }],
  })

  pieChart = echarts.init(pieRef.value)
  pieChart.setOption({
    tooltip: { trigger: 'item' },
    legend: { bottom: 0 },
    series: [{
      type: 'pie',
      radius: ['42%', '68%'],
      label: { formatter: '{b}\n{d}%' },
      data: [
        { name: '直达', value: 42, itemStyle: { color: '#16a34a' } },
        { name: '同站换乘', value: 36, itemStyle: { color: '#1677ff' } },
        { name: '出站换乘', value: 22, itemStyle: { color: '#f59e0b' } },
      ],
    }],
  })

  window.addEventListener('resize', resize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', resize)
  barChart?.dispose()
  pieChart?.dispose()
})
</script>

<style scoped>
.stat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 18px; }
.stat-card { padding: 20px; display: flex; align-items: center; gap: 14px; }
.stat-icon { width: 44px; height: 44px; border-radius: 12px; display: grid; place-items: center; font-size: 20px; }
.stat-icon.blue { background: #e8f1ff; color: #1677ff; }
.stat-icon.green { background: #e7f8ef; color: #16a34a; }
.stat-icon.purple { background: #f3e8ff; color: #7c3aed; }
.stat-icon.orange { background: #fff4e5; color: #d97706; }
.stat-card strong { display: block; font-size: 24px; }
.stat-card span { color: var(--muted); font-size: 12px; }
.chart-grid { display: grid; grid-template-columns: 1.4fr 1fr; gap: 16px; }
.chart-card { padding: 18px 20px; }
.chart-title { font-weight: 700; margin-bottom: 8px; }
.chart { height: 320px; }
</style>
