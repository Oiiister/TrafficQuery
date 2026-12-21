<template>
  <div class="home">
    <section class="hero">
      <div class="hero-copy">
        <div class="hero-pill">武汉地铁 · 直达与换乘查询</div>
        <h1>从一个站，到另一个站</h1>
        <p>输入起点和终点，系统会给出直达、一次换乘、两次换乘方案，并按换乘次数与站数排序。</p>
      </div>

      <div class="quick-card card">
        <div class="quick-title">快速查询</div>
        <div class="quick-row">
          <el-select v-model="from" filterable placeholder="起点站" size="large">
            <el-option v-for="s in allStations" :key="s" :label="s" :value="s" />
          </el-select>
          <el-button circle class="swap" @click="swap"><el-icon><Switch /></el-icon></el-button>
          <el-select v-model="to" filterable placeholder="终点站" size="large">
            <el-option v-for="s in allStations" :key="s" :label="s" :value="s" />
          </el-select>
        </div>
        <el-button type="primary" size="large" class="quick-btn" @click="goQuery">
          <el-icon><Search /></el-icon> 查询路线
        </el-button>
      </div>
    </section>

    <section class="stats">
      <div class="stat card"><strong>7</strong><span>条线路</span></div>
      <div class="stat card"><strong>150+</strong><span>座车站</span></div>
      <div class="stat card"><strong>3</strong><span>种分配算法</span></div>
      <div class="stat card"><strong>2</strong><span>次换乘上限</span></div>
    </section>

    <section class="section">
      <div class="page-head">
        <div>
          <h2>核心功能</h2>
          <p>围绕“直达 + 换乘”设计的最小闭环</p>
        </div>
      </div>
      <div class="features">
        <div class="feature card">
          <div class="feature-icon blue"><el-icon><Guide /></el-icon></div>
          <h3>直达查询</h3>
          <p>同线路同方向，直接给出站数与预计时间。</p>
        </div>
        <div class="feature card">
          <div class="feature-icon purple"><el-icon><Switch /></el-icon></div>
          <h3>换乘方案</h3>
          <p>支持同站换乘与出站虚拟换乘，例如复兴路 ⇄ 紫阳湖。</p>
        </div>
        <div class="feature card">
          <div class="feature-icon green"><el-icon><Star /></el-icon></div>
          <h3>收藏线路</h3>
          <p>收藏常用线路，下次查询不用再找。</p>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="page-head">
        <div>
          <h2>热门线路</h2>
          <p>点击查看线路站点序列</p>
        </div>
        <el-button text type="primary" @click="router.push('/query')">去查询 →</el-button>
      </div>
      <div class="line-grid">
        <div
          v-for="line in lines.slice(0, 4)"
          :key="line.id"
          class="line-card card"
          @click="router.push('/lines/' + line.id)"
        >
          <div class="line-bar" :style="{ background: line.color }"></div>
          <div class="line-body">
            <div class="line-top">
              <span class="line-name">{{ line.name }}</span>
              <el-tag size="small" :color="line.color" effect="dark" style="border: none">{{ line.stationCount }} 站</el-tag>
            </div>
            <div class="line-meta">首班 {{ line.first }} · 末班 {{ line.last }}</div>
            <div class="line-stations">
              {{ (lineStations[line.id] || []).slice(0, 3).join(' · ') }} ...
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { allStations, lineStations, lines } from '../data/metro'

const router = useRouter()
const from = ref('')
const to = ref('')

function swap() {
  const tmp = from.value
  from.value = to.value
  to.value = tmp
}

function goQuery() {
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
.quick-card { background: #fff; color: var(--text); padding: 24px; align-self: center; }
.quick-title { font-weight: 700; margin-bottom: 16px; }
.quick-row { display: flex; align-items: center; gap: 8px; }
.quick-row .el-select { flex: 1; }
.swap { flex-shrink: 0; }
.quick-btn { width: 100%; margin-top: 16px; }
.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin: 22px 0 8px; }
.stat { padding: 18px 20px; display: flex; flex-direction: column; gap: 4px; }
.stat strong { font-size: 26px; color: var(--primary); }
.stat span { color: var(--muted); font-size: 12px; }
.section { margin-top: 30px; }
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
.line-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.line-card { display: flex; overflow: hidden; cursor: pointer; transition: 0.2s; }
.line-card:hover { transform: translateY(-3px); box-shadow: 0 16px 36px rgba(15, 23, 42, 0.12); }
.line-bar { width: 6px; flex-shrink: 0; }
.line-body { padding: 16px; flex: 1; min-width: 0; }
.line-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.line-name { font-weight: 700; }
.line-meta { color: var(--muted); font-size: 12px; margin-top: 8px; }
.line-stations { color: #9ca3af; font-size: 12px; margin-top: 8px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
@media (max-width: 1000px) {
  .hero { grid-template-columns: 1fr; }
  .stats, .features, .line-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .stats, .features, .line-grid { grid-template-columns: 1fr; }
  .hero-copy h1 { font-size: 30px; }
}
</style>
