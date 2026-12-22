<template>
  <div class="metro-map-wrap">
    <svg
      v-if="projection"
      class="metro-map"
      :viewBox="`0 0 ${W} ${H}`"
      preserveAspectRatio="xMidYMid meet"
    >
      <!-- 线路：底色条（先画粗一点的白描边，再画线路本体，交叉处更清晰） -->
      <g class="lines">
        <template v-for="line in lineShapes" :key="line.id">
          <polyline
            :points="line.points"
            fill="none"
            stroke="#ffffff"
            :stroke-width="hasActive && activeLineIds.has(line.id) ? 15 : 12"
            :opacity="lineOpacity(line.id) * 0.9"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
          <polyline
            :points="line.points"
            fill="none"
            :stroke="line.color"
            :stroke-width="hasActive && activeLineIds.has(line.id) ? 10 : 7.5"
            :opacity="lineOpacity(line.id)"
            stroke-linecap="round"
            stroke-linejoin="round"
          />
        </template>
      </g>

      <!-- 站点：普通站 白底彩色圈；换乘站 白底黑圈且更大 -->
      <g class="stations">
        <circle
          v-for="st in stationList"
          :key="st.id"
          :cx="st.x"
          :cy="st.y"
          :r="stationRadius(st)"
          :fill="stationFill(st)"
          :stroke="stationStroke(st)"
          :stroke-width="st.transfer || activeStationIds.has(st.id) ? 2.4 : 1.8"
          :opacity="stationOpacity(st)"
        >
          <title>{{ st.name }}</title>
        </circle>
      </g>

      <!-- 高亮：选中方案的乘车段 -->
      <g class="highlight">
        <polyline
          v-for="(seg, i) in activeSegments"
          :key="'seg' + i"
          :points="seg.points"
          fill="none"
          :stroke="seg.color"
          stroke-width="10"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
        <!-- 出站虚拟换乘：虚线 -->
        <line
          v-for="(w, i) in walkLinks"
          :key="'walk' + i"
          :x1="w.x1"
          :y1="w.y1"
          :x2="w.x2"
          :y2="w.y2"
          stroke="#d97706"
          stroke-width="3.5"
          stroke-dasharray="8 6"
        />
      </g>

      <!-- 起终点标记 -->
      <g class="endpoints" v-if="startPoint && endPoint">
        <circle :cx="startPoint.x" :cy="startPoint.y" r="10" fill="none" stroke="#16a34a" stroke-width="3" />
        <circle :cx="endPoint.x" :cy="endPoint.y" r="10" fill="none" stroke="#dc2626" stroke-width="3" />
      </g>

      <!-- 站名 -->
      <g class="labels">
        <text
          v-for="lb in labels"
          :key="'t' + lb.id"
          :x="lb.x"
          :y="lb.y"
          :text-anchor="lb.anchor"
          dominant-baseline="middle"
          :class="['label', { strong: lb.strong }]"
        >
          {{ lb.name }}
        </text>
      </g>

      <!-- 线路牌（终点处的彩色胶囊） -->
      <g class="badges">
        <g v-for="badge in lineBadges" :key="badge.id">
          <rect
            :x="badge.x - badge.w / 2"
            :y="badge.y - 10"
            :width="badge.w"
            :height="20"
            rx="10"
            :fill="badge.color"
          />
          <text
            :x="badge.x"
            :y="badge.y + 4"
            text-anchor="middle"
            class="badge-text"
          >{{ badge.label }}</text>
        </g>
      </g>
    </svg>

    <div v-else class="map-empty">
      <el-empty description="暂无线路数据" />
    </div>

    <div class="map-legend" v-if="network && network.lines.length">
      <span
        v-for="line in network.lines"
        :key="line.line_id"
        class="legend-pill"
        :style="{ background: line.color || '#1677ff' }"
      >{{ line.line_name }}</span>
      <span class="legend-note"><i class="legend-transfer"></i>换乘站</span>
      <span class="legend-note"><i class="legend-walk"></i>出站换乘</span>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  network: { type: Object, default: null },
  activePlan: { type: Object, default: null },
})

const W = 1000
const H = 760
const PAD = 30

/** 经纬度 → 画布坐标：等比缩放（按纬度做 cos 修正，避免东西向被压扁） */
const projection = computed(() => {
  const pts = []
  for (const line of props.network?.lines || []) {
    for (const s of line.stations) {
      if (s.lat != null && s.lng != null) pts.push([s.lng, s.lat])
    }
  }
  if (pts.length === 0) return null

  const lngs = pts.map((p) => p[0])
  const lats = pts.map((p) => p[1])
  const minLng = Math.min(...lngs)
  const maxLng = Math.max(...lngs)
  const minLat = Math.min(...lats)
  const maxLat = Math.max(...lats)

  const latMid = (minLat + maxLat) / 2
  const kx = Math.cos((latMid * Math.PI) / 180)
  const spanX = Math.max((maxLng - minLng) * kx, 1e-6)
  const spanY = Math.max(maxLat - minLat, 1e-6)
  const scale = Math.min((W - PAD * 2) / spanX, (H - PAD * 2) / spanY)
  const offsetX = (W - spanX * scale) / 2
  const offsetY = (H - spanY * scale) / 2

  return {
    x: (lng) => offsetX + (lng - minLng) * kx * scale,
    y: (lat) => offsetY + (maxLat - lat) * scale,
  }
})

const stationMap = computed(() => {
  const map = new Map()
  const p = projection.value
  if (!p) return map
  for (const line of props.network?.lines || []) {
    for (const s of line.stations) {
      if (s.lat == null || s.lng == null) continue
      if (!map.has(s.station_id)) {
        map.set(s.station_id, {
          id: s.station_id,
          name: s.station_name,
          x: p.x(s.lng),
          y: p.y(s.lat),
          transfer: s.transfer,
          color: line.color || '#1677ff',
        })
      }
    }
  }
  return map
})

const stationList = computed(() => [...stationMap.value.values()])

const lineShapes = computed(() => {
  const p = projection.value
  if (!p) return []
  return (props.network?.lines || [])
    .map((line) => ({
      id: line.line_id,
      color: line.color || '#1677ff',
      points: line.stations
        .filter((s) => s.lat != null && s.lng != null)
        .map((s) => `${p.x(s.lng).toFixed(1)},${p.y(s.lat).toFixed(1)}`)
        .join(' '),
    }))
    .filter((l) => l.points)
})

/** 线路两端贴一个“2号线”彩色胶囊，仿官方线路图 */
const lineBadges = computed(() => {
  const p = projection.value
  if (!p) return []
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v))
  const badges = []

  for (const line of props.network?.lines || []) {
    const sts = line.stations.filter((s) => s.lat != null && s.lng != null)
    if (sts.length < 2) continue
    const pairs = [
      [sts[1], sts[0]],
      [sts[sts.length - 2], sts[sts.length - 1]],
    ]
    for (let k = 0; k < 2; k++) {
      const [inner, end] = pairs[k]
      const x1 = p.x(inner.lng)
      const y1 = p.y(inner.lat)
      const x2 = p.x(end.lng)
      const y2 = p.y(end.lat)
      const dx = x2 - x1
      const dy = y2 - y1
      const len = Math.hypot(dx, dy) || 1
      const w = 16 + (line.line_name || '').length * 12
      badges.push({
        id: `${line.line_id}-${k}`,
        label: line.line_name,
        color: line.color || '#1677ff',
        w,
        x: clamp(x2 + (dx / len) * 32, w / 2 + 4, W - w / 2 - 4),
        y: clamp(y2 + (dy / len) * 30, 16, H - 16),
      })
    }
  }
  return badges
})

const rideSegments = computed(() =>
  (props.activePlan?.segments || []).filter((s) => s.kind === 'ride')
)

const hasActive = computed(() => rideSegments.value.length > 0)
const activeLineIds = computed(() => new Set(rideSegments.value.map((s) => s.line_id)))

const activeStationIds = computed(() => {
  const ids = new Set()
  for (const seg of props.activePlan?.segments || []) {
    if (seg.kind === 'ride') (seg.station_ids || []).forEach((id) => ids.add(id))
    if (seg.kind === 'transfer') {
      if (seg.from_station_id) ids.add(seg.from_station_id)
      if (seg.to_station_id) ids.add(seg.to_station_id)
    }
  }
  return ids
})

const activeSegments = computed(() =>
  rideSegments.value
    .map((seg) => ({
      color: seg.color || '#1677ff',
      points: (seg.station_ids || [])
        .map((id) => stationMap.value.get(id))
        .filter(Boolean)
        .map((s) => `${s.x.toFixed(1)},${s.y.toFixed(1)}`)
        .join(' '),
    }))
    .filter((s) => s.points)
)

const walkLinks = computed(() => {
  const links = []
  for (const seg of props.activePlan?.segments || []) {
    if (seg.kind === 'transfer' && seg.same_station === false) {
      const a = stationMap.value.get(seg.from_station_id)
      const b = stationMap.value.get(seg.to_station_id)
      if (a && b) links.push({ x1: a.x, y1: a.y, x2: b.x, y2: b.y })
    }
  }
  return links
})

const startPoint = computed(() => {
  const first = rideSegments.value[0]
  return first?.station_ids?.length ? stationMap.value.get(first.station_ids[0]) : null
})

const endPoint = computed(() => {
  const last = rideSegments.value[rideSegments.value.length - 1]
  return last?.station_ids?.length
    ? stationMap.value.get(last.station_ids[last.station_ids.length - 1])
    : null
})

/**
 * 站名避让：按「高亮站 / 换乘站 / 其它」优先级依次尝试
 * 右 → 左 → 上 → 下 四个位置，跟已摆放的标签、站点圆点都冲突就跳过，
 * 保证不糊成一片（被跳过的站仍可鼠标悬停看 <title>）。
 */
/** 线路上的采样点：标签不能压在线上 */
const linePoints = computed(() => {
  const pts = []
  const p = projection.value
  if (!p) return pts
  const add = (x1, y1, x2, y2) => {
    const steps = Math.max(2, Math.round(Math.hypot(x2 - x1, y2 - y1) / 6))
    for (let i = 0; i <= steps; i++) {
      const t = i / steps
      pts.push({ x: x1 + (x2 - x1) * t, y: y1 + (y2 - y1) * t })
    }
  }
  for (const line of props.network?.lines || []) {
    const sts = line.stations.filter((s) => s.lat != null && s.lng != null)
    for (let i = 0; i + 1 < sts.length; i++) {
      add(p.x(sts[i].lng), p.y(sts[i].lat), p.x(sts[i + 1].lng), p.y(sts[i + 1].lat))
    }
  }
  return pts
})

const labels = computed(() => {
  const FONT = 10.5
  const H_LABEL = FONT + 2
  const placed = []
  const dots = stationList.value.map((s) => ({
    x1: s.x - 6,
    y1: s.y - 6,
    x2: s.x + 6,
    y2: s.y + 6,
  }))
  const linePts = linePoints.value
  const hit = (a, b) => a.x1 < b.x2 && a.x2 > b.x1 && a.y1 < b.y2 && a.y2 > b.y1
  const hitsLine = (rect) =>
    linePts.some(
      (p) =>
        p.x > rect.x1 - 2 && p.x < rect.x2 + 2 && p.y > rect.y1 - 2 && p.y < rect.y2 + 2
    )

  const priority = (st) =>
    activeStationIds.value.has(st.id) ? 3 : st.transfer ? 2 : 1

  const order = [...stationList.value].sort((a, b) => priority(b) - priority(a))
  const out = []

  for (const st of order) {
    const w = st.name.length * FONT + 4
    const cands = [
      { x: st.x + 9, y: st.y - H_LABEL / 2, anchor: 'start' },
      { x: st.x - 9 - w, y: st.y - H_LABEL / 2, anchor: 'start' },
      { x: st.x - w / 2, y: st.y - H_LABEL - 8, anchor: 'start' },
      { x: st.x - w / 2, y: st.y + 8, anchor: 'start' },
    ]
    for (const c of cands) {
      const rect = { x1: c.x, y1: c.y, x2: c.x + w, y2: c.y + H_LABEL }
      if (rect.x1 < 2 || rect.x2 > W - 2 || rect.y1 < 2 || rect.y2 > H - 2) continue
      if (placed.some((p) => hit(p, rect))) continue
      if (dots.some((d) => hit(d, rect))) continue
      if (hitsLine(rect)) continue
      placed.push(rect)
      out.push({
        id: st.id,
        name: st.name,
        x: c.x,
        y: c.y + H_LABEL / 2,
        anchor: c.anchor,
        strong: activeStationIds.value.has(st.id),
      })
      break
    }
  }
  return out
})

function lineOpacity(lineId) {
  if (!hasActive.value) return 1
  return activeLineIds.value.has(lineId) ? 1 : 0.15
}

function stationRadius(st) {
  if (activeStationIds.value.has(st.id)) return 6.5
  return st.transfer ? 6 : 3.6
}

function stationFill(st) {
  if (activeStationIds.value.has(st.id)) return '#1f2937'
  return '#ffffff'
}

function stationStroke(st) {
  if (st.transfer) return '#111827'
  return st.color
}

function stationOpacity(st) {
  if (!hasActive.value) return 1
  return activeStationIds.value.has(st.id) ? 1 : 0.32
}
</script>

<style scoped>
.metro-map-wrap {
  position: relative;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #ffffff;
  border-radius: 10px;
}
.metro-map { width: 100%; height: 100%; flex: 1; min-height: 0; }
.label {
  font-size: 10.5px;
  fill: #4b5563;
  pointer-events: none;
  paint-order: stroke;
  stroke: #ffffff;
  stroke-width: 3;
  stroke-linejoin: round;
}
.label.strong { fill: #111827; font-weight: 700; font-size: 12px; }
.badge-text { font-size: 11px; fill: #ffffff; font-weight: 700; pointer-events: none; }
.map-empty { flex: 1; display: grid; place-items: center; }
.map-legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  padding: 8px 4px 2px;
  font-size: 12px;
  color: var(--muted);
}
.legend-pill {
  display: inline-block;
  padding: 1px 10px;
  border-radius: 999px;
  color: #fff;
  font-size: 11px;
  font-weight: 600;
  line-height: 18px;
}
.legend-note { display: inline-flex; align-items: center; gap: 5px; }
.legend-transfer {
  width: 11px; height: 11px; border-radius: 50%;
  border: 2px solid #111827; background: #fff; display: inline-block;
}
.legend-walk {
  width: 14px; height: 0; border-top: 3px dashed #d97706; display: inline-block;
}
</style>
