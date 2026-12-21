<template>
  <div>
    <div class="stat-grid">
      <div class="stat-card card">
        <div class="stat-icon blue"><el-icon><Guide /></el-icon></div>
        <div><strong>{{ lineCount ?? '—' }}</strong><span>线路总数</span></div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon green"><el-icon><Location /></el-icon></div>
        <div><strong>{{ stationCount ?? '—' }}</strong><span>站点总数</span></div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon purple"><el-icon><User /></el-icon></div>
        <div><strong>{{ userCount ?? '—' }}</strong><span>注册用户</span></div>
      </div>
      <div class="stat-card card">
        <div class="stat-icon orange"><el-icon><TrendCharts /></el-icon></div>
        <div><strong>{{ todayQueryCount ?? '—' }}</strong><span>今日查询</span></div>
      </div>
    </div>

    <div class="chart-grid">
      <div class="card chart-card">
        <div class="chart-title">各线路站点数</div>
        <el-empty description="暂无统计数据" />
      </div>
      <div class="card chart-card">
        <div class="chart-title">方案类型占比</div>
        <el-empty description="暂无统计数据" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

// 统计数据待接入后端接口，先留空（null 显示为「—」）
const lineCount = ref(null)
const stationCount = ref(null)
const userCount = ref(null)
const todayQueryCount = ref(null)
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
.chart-card { padding: 18px 20px; min-height: 380px; }
.chart-title { font-weight: 700; margin-bottom: 8px; }
</style>
