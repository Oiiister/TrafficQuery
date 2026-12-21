<template>
  <div class="line-detail">
    <div v-if="!line" class="card empty-card">
      <el-empty description="暂无线路数据" />
      <div class="empty-actions">
        <el-button type="primary" @click="router.push('/')">返回首页</el-button>
      </div>
    </div>

    <template v-else>
      <div class="line-hero card">
        <div class="line-color" :style="{ background: line.color }"></div>
        <div class="line-head-info">
          <div class="line-title">
            <span class="name">{{ line.name }}</span>
            <el-tag :color="line.color" effect="dark" style="border: none">{{ stations.length }} 站</el-tag>
          </div>
          <div class="line-sub">首班 {{ line.first }} · 末班 {{ line.last }}</div>
        </div>
        <el-button type="primary" plain @click="collect">收藏线路</el-button>
      </div>

      <div class="detail-grid">
        <div class="station-card card">
          <div class="card-title">站点序列（上行）</div>
          <el-empty v-if="stations.length === 0" description="暂无站点数据" />
          <el-timeline v-else class="timeline">
            <el-timeline-item
              v-for="(station, index) in stations"
              :key="station.stationId ?? station.name ?? index"
              :timestamp="'第 ' + (index + 1) + ' 站'"
              placement="top"
              :color="line.color"
            >
              <div class="station-row">
                <span class="station-name">{{ station.name }}</span>
                <el-tag v-if="station.transfer" size="small" type="warning" effect="plain">换乘</el-tag>
              </div>
            </el-timeline-item>
          </el-timeline>
        </div>

        <div class="side-card card">
          <div class="card-title">线路信息</div>
          <div class="info-row"><span>线路名称</span><strong>{{ line.name }}</strong></div>
          <div class="info-row"><span>车站数量</span><strong>{{ stations.length }} 站</strong></div>
          <div class="info-row"><span>首班时间</span><strong>{{ line.first || '—' }}</strong></div>
          <div class="info-row"><span>末班时间</span><strong>{{ line.last || '—' }}</strong></div>
          <div class="info-row"><span>换乘站</span><strong>{{ transferCount }} 个</strong></div>
          <el-divider />
          <el-button type="primary" class="back-btn" @click="router.push('/query')">去查换乘路线</el-button>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'

const router = useRouter()

// 线路详情待接入后端接口，先留空
const line = ref(null)
const stations = ref([])
const transferCount = computed(() => stations.value.filter((s) => s.transfer).length)

function collect() {
  ElMessage.info('收藏功能待接入后端')
}
</script>

<style scoped>
.line-hero { display: flex; align-items: center; gap: 18px; padding: 22px 24px; margin-bottom: 20px; }
.line-color { width: 8px; height: 52px; border-radius: 999px; }
.line-head-info { flex: 1; }
.line-title { display: flex; align-items: center; gap: 12px; }
.line-title .name { font-size: 24px; font-weight: 800; }
.line-sub { color: var(--muted); font-size: 12px; margin-top: 6px; }
.detail-grid { display: grid; grid-template-columns: 1fr 300px; gap: 20px; align-items: start; }
.station-card, .side-card { padding: 22px; }
.card-title { font-weight: 700; margin-bottom: 18px; }
.timeline { padding-left: 4px; }
.station-row { display: flex; align-items: center; gap: 10px; }
.station-name { font-size: 14px; }
.info-row { display: flex; justify-content: space-between; padding: 9px 0; font-size: 13px; color: var(--muted); }
.info-row strong { color: var(--text); }
.back-btn { width: 100%; }
.empty-card { padding: 40px; }
.empty-actions { text-align: center; margin-top: 8px; }
@media (max-width: 900px) { .detail-grid { grid-template-columns: 1fr; } }
</style>
