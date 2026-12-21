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
        <div v-if="!hasStations" class="quick-hint">站点数据尚未录入，管理员录入后即可查询</div>
      </div>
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
          <h2>线路概览</h2>
          <p>点击查看线路站点序列</p>
        </div>
      </div>
      <div class="card empty-block">
        <el-empty description="暂无线路数据" />
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()

// 站点/线路数据待接入后端接口，先留空
const stations = ref([])
const hasStations = computed(() => stations.value.length > 0)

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
.quick-card { background: #fff; color: var(--text); padding: 24px; align-self: center; }
.quick-title { font-weight: 700; margin-bottom: 16px; }
.quick-row { display: flex; align-items: center; gap: 8px; }
.quick-row .el-select { flex: 1; }
.swap { flex-shrink: 0; }
.quick-btn { width: 100%; margin-top: 16px; }
.quick-hint { margin-top: 12px; font-size: 12px; color: var(--muted); text-align: center; }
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
.empty-block { padding: 20px; }
@media (max-width: 1000px) {
  .hero { grid-template-columns: 1fr; }
  .features { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .features { grid-template-columns: 1fr; }
  .hero-copy h1 { font-size: 30px; }
}
</style>
