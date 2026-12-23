<template>
  <div class="metro-map-wrap" ref="wrapRef">
    <template v-if="projection">
      <!-- 缩放/复位按钮 -->
      <div class="map-tools">
        <el-button circle size="small" title="放大" @click="zoomBy(1.25)">
          <el-icon><Plus /></el-icon>
        </el-button>
        <el-button circle size="small" title="缩小" @click="zoomBy(0.8)">
          <el-icon><Minus /></el-icon>
        </el-button>
        <el-button circle size="small" title="复位" @click="resetView">
          <el-icon><Refresh /></el-icon>
        </el-button>
      </div>

      <svg
        ref="svgRef"
        class="metro-map"
        :class="{ dragging }"
        :viewBox="`0 0 ${canvas.w} ${canvas.h}`"
        preserveAspectRatio="xMidYMid meet"
        @wheel.prevent="onWheel"
        @mousedown.prevent="onDragStart"
        @mousemove="onDragMove"
        @mouseup="onDragEnd"
        @mouseleave="onDragEnd"
      >
        <g :transform="`translate(${pan.x} ${pan.y}) scale(${zoom})`">
          <!-- 线路：白色描边 + 线路色 -->
          <g class="lines">
            <template v-for="line in lineShapes" :key="line.id">
              <polyline
                :points="line.points"
                fill="none"
                stroke="#ffffff"
                :stroke-width="9"
                :opacity="lineOpacity(line.id) * 0.9"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <polyline
                :points="line.points"
                fill="none"
                :stroke="line.color"
                :stroke-width="5.6"
                :opacity="lineOpacity(line.id)"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </template>
          </g>

          <!-- 高亮 -->
          <g class="highlight">
            <polyline
              v-for="(seg, i) in activeSegments"
              :key="'segW' + i"
              :points="seg.points"
              fill="none"
              stroke="#ffffff"
              stroke-width="11"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
            <polyline
              v-for="(seg, i) in activeSegments"
              :key="'seg' + i"
              :points="seg.points"
              fill="none"
              :stroke="seg.color"
              stroke-width="7.6"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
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

          <!-- 站点 -->
          <g class="stations">
            <circle
              v-for="st in stationList"
              :key="st.id"
              :cx="st.x"
              :cy="st.y"
              :r="stationRadius(st)"
              :fill="stationFill(st)"
              :stroke="stationStroke(st)"
              :stroke-width="stationStrokeWidth(st)"
              :stroke-dasharray="stationDash(st)"
              :opacity="stationOpacity(st)"
            >
              <title>{{ st.status === 0 ? `${st.name}（停用）` : st.name }}</title>
            </circle>
          </g>

          <!-- 站名（含引线） -->
          <g class="labels">
            <line
              v-for="lb in labels.filter((l) => l.leader)"
              :key="'ld' + lb.id"
              :x1="lb.leader.x1"
              :y1="lb.leader.y1"
              :x2="lb.leader.x2"
              :y2="lb.leader.y2"
              stroke="#dbe3ec"
              stroke-width="0.8"
            />
            <text
              v-for="lb in labels"
              :key="'t' + lb.id"
              :x="lb.x"
              :y="lb.y"
              :text-anchor="lb.anchor"
              dominant-baseline="middle"
              :class="['label', { strong: lb.strong, disabled: lb.disabled }]"
            >
              {{ lb.name }}
            </text>
          </g>

          <!-- 悬浮热区：比圆点大一圈，方便鼠标命中 -->
          <g class="hits">
            <circle
              v-for="st in stationList"
              :key="'hit' + st.id"
              :cx="st.x"
              :cy="st.y"
              r="9"
              fill="transparent"
              @mouseenter="showTip(st, $event)"
              @mouseleave="hovered = null"
            />
          </g>

          <!-- 线路牌 -->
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
              <text :x="badge.x" :y="badge.y + 4" text-anchor="middle" class="badge-text">{{ badge.label }}</text>
            </g>
          </g>
        </g>
      </svg>

      <div v-if="hovered" class="map-tip" :style="{ left: hovered.x + 'px', top: hovered.y + 'px' }">
        <div class="map-tip-title">
          <span>{{ hovered.name }}</span>
          <span v-if="hovered.disabled" class="map-tip-badge">停用</span>
        </div>
        <div v-if="hovered.disabled" class="map-tip-note">
          可乘车经过、可作为起终点，不可在此换乘
        </div>
      </div>

      <div class="map-legend">
        <span
          v-for="line in network.lines"
          :key="line.line_id"
          class="legend-pill"
          :style="{ background: line.color || '#1677ff' }"
        >{{ line.line_name }}</span>
        <span class="legend-note"><i class="legend-transfer"></i>换乘站</span>
        <span class="legend-note"><i class="legend-walk"></i>出站换乘</span>
        <span class="legend-note"><i class="legend-disabled"></i>停用站（可经过，不可换乘）</span>
        <span class="legend-hint">滚轮缩放 · 拖动平移</span>
      </div>
    </template>

    <div v-else class="map-empty">
      <el-empty description="暂无线路数据" />
    </div>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  network: { type: Object, default: null },
  activePlan: { type: Object, default: null },
})

// 线网铺满宽度：宽度固定 1000 单位，高度按经纬度比例算，不再留大片空白
const BASE_W = 1000
// 边距要够宽：端点处除了站名，还要给“线路牌”留出位置，不能压住端点站
const PAD = 84

/** 经纬度 → 画布坐标（按纬度做 cos 修正；画布尺寸贴合线网外形） */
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
  const scale = (BASE_W - PAD * 2) / spanX
  const w = BASE_W
  const h = spanY * scale + PAD * 2

  return {
    w,
    h,
    x: (lng) => PAD + (lng - minLng) * kx * scale,
    y: (lat) => PAD + (maxLat - lat) * scale,
  }
})

const canvas = computed(() => ({
  w: projection.value?.w ?? BASE_W,
  h: projection.value?.h ?? 700,
}))

/* ---------------- 缩放 / 平移 ---------------- */
const svgRef = ref(null)
const wrapRef = ref(null)
const hovered = ref(null)
const zoom = ref(1)
const pan = ref({ x: 0, y: 0 })
const dragging = ref(false)
let dragOrigin = null

function svgPoint(evt) {
  const svg = svgRef.value
  if (!svg) return { x: 0, y: 0 }
  const pt = svg.createSVGPoint()
  pt.x = evt.clientX
  pt.y = evt.clientY
  const p = pt.matrixTransform(svg.getScreenCTM().inverse())
  return { x: p.x, y: p.y }
}

function zoomAt(nextZoom, point) {
  const z0 = zoom.value
  const z1 = Math.min(6, Math.max(1, nextZoom))
  if (z1 === z0) return
  // 以鼠标位置为中心缩放：world = (point - pan) / z0
  const ratio = z1 / z0
  pan.value = {
    x: point.x - ratio * (point.x - pan.value.x),
    y: point.y - ratio * (point.y - pan.value.y),
  }
  zoom.value = z1
  if (z1 === 1) pan.value = { x: 0, y: 0 }
}

function onWheel(evt) {
  const p = svgPoint(evt)
  zoomAt(zoom.value * (evt.deltaY < 0 ? 1.15 : 1 / 1.15), p)
}

function zoomBy(factor) {
  zoomAt(zoom.value * factor, { x: canvas.value.w / 2, y: canvas.value.h / 2 })
}

function resetView() {
  zoom.value = 1
  pan.value = { x: 0, y: 0 }
}

defineExpose({ resetView })

function onDragStart(evt) {
  const p = svgPoint(evt)
  dragging.value = true
  dragOrigin = { x: p.x - pan.value.x, y: p.y - pan.value.y }
}

function onDragMove(evt) {
  if (!dragging.value) return
  const p = svgPoint(evt)
  pan.value = { x: p.x - dragOrigin.x, y: p.y - dragOrigin.y }
}

function onDragEnd() {
  dragging.value = false
}

function showTip(station, evt) {
  const wrap = wrapRef.value?.getBoundingClientRect()
  const el = evt.currentTarget
  if (!wrap || !el) return
  // 以“站点圆点的中心”为准（不是鼠标位置），这样气泡始终正对节点
  const r = el.getBoundingClientRect()
  hovered.value = {
    name: station.name,
    disabled: station.status === 0,
    x: r.left + r.width / 2 - wrap.left,
    y: r.top + r.height / 2 - wrap.top,
  }
}

// 换了一条线网（或首次加载）时把视图复位
watch(() => props.network, resetView)

/* ---------------- 几何数据 ---------------- */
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
          status: s.status ?? 1,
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

const lineBadges = computed(() => {
  const p = projection.value
  if (!p) return []
  const clampX = (v, w) => Math.max(w / 2 + 4, Math.min(p.w - w / 2 - 4, v))
  const clampY = (v) => Math.max(16, Math.min(p.h - 16, v))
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
      // 牌子的近端要离站点至少 22px，所以中心距离 = 22 + w/2
      const gap = 10 + w / 2
      badges.push({
        id: `${line.line_id}-${k}`,
        label: line.line_name,
        color: line.color || '#1677ff',
        w,
        stationId: end.station_id,
        x: clampX(x2 + (dx / len) * gap, w),
        y: clampY(y2 + (dy / len) * gap),
      })
    }
  }
  return badges
})

const terminusIds = computed(
  () => new Set(lineBadges.value.map((b) => b.stationId).filter((id) => id != null))
)

const rideSegments = computed(
  () => (props.activePlan?.segments || []).filter((s) => s.kind === 'ride')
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

/* ---------------- 站名避让 ---------------- */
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

/** 需要标注站名的站：线路起终点 + 换乘站 + 当前方案的起点/终点/换乘站 */
const labelIds = computed(() => {
  const ids = new Set(terminusIds.value)
  for (const st of stationList.value) {
    if (st.transfer || st.status === 0) ids.add(st.id)
  }
  for (const seg of props.activePlan?.segments || []) {
    if (seg.from_station_id) ids.add(seg.from_station_id)
    if (seg.to_station_id) ids.add(seg.to_station_id)
  }
  return ids
})

const labels = computed(() => {
  const FONT = 11
  const H_LABEL = FONT + 2
  const W = canvas.value.w
  const H = canvas.value.h

  const placed = lineBadges.value.map((b) => ({
    x1: b.x - b.w / 2,
    y1: b.y - 10,
    x2: b.x + b.w / 2,
    y2: b.y + 10,
  }))
  const dots = stationList.value.map((s) => ({ x1: s.x - 6, y1: s.y - 6, x2: s.x + 6, y2: s.y + 6 }))
  const linePts = linePoints.value
  const hit = (a, b) => a.x1 < b.x2 && a.x2 > b.x1 && a.y1 < b.y2 && a.y2 > b.y1
  const hitsLine = (rect) =>
    linePts.some((p) => p.x > rect.x1 - 2 && p.x < rect.x2 + 2 && p.y > rect.y1 - 2 && p.y < rect.y2 + 2)
  const free = (rect) =>
    rect.x1 >= 2 &&
    rect.x2 <= W - 2 &&
    rect.y1 >= 2 &&
    rect.y2 <= H - 2 &&
    !placed.some((p) => hit(p, rect)) &&
    !dots.some((d) => hit(d, rect)) &&
    !hitsLine(rect)

  const priority = (st) =>
    activeStationIds.value.has(st.id) ? 3 : st.status === 0 ? 2.5 : st.transfer ? 2 : 1
  const targets = stationList.value
    .filter((st) => labelIds.value.has(st.id))
    .sort((a, b) => priority(b) - priority(a))

  const out = []
  for (const st of targets) {
    const name = st.status === 0 ? `${st.name}（停用）` : st.name
    const w = name.length * FONT + 4
    const cands = []

    cands.push(
      [st.x + 10, st.y - H_LABEL / 2],
      [st.x - 10 - w, st.y - H_LABEL / 2],
      [st.x - w / 2, st.y - H_LABEL - 13],
      [st.x - w / 2, st.y + 13],
      [st.x + 10, st.y + 13],
      [st.x - 10 - w, st.y + 13],
      [st.x + 10, st.y - H_LABEL - 13],
      [st.x - 10 - w, st.y - H_LABEL - 13],
    )
    let done = false
    for (const [x, y] of cands) {
      const rect = { x1: x, y1: y, x2: x + w, y2: y + H_LABEL }
      if (!free(rect)) continue
      placed.push(rect)
      out.push({
        id: st.id,
        name,
        x,
        y: y + H_LABEL / 2,
        anchor: 'start',
        strong: activeStationIds.value.has(st.id),
        disabled: st.status === 0,
      })
      done = true
      break
    }

    if (done) continue

    // 实在挤不下：围绕站点一圈圈找空位，拉一条细引线
    outer: for (const r of [22, 30, 40, 52, 66, 82]) {
      for (const deg of [0, 30, -30, 60, -60, 90, -90, 120, -120, 150, -150, 180]) {
        const rad = (deg * Math.PI) / 180
        const cx = st.x + Math.cos(rad) * r
        const cy = st.y + Math.sin(rad) * r
        const right = Math.cos(rad) >= 0
        const x = right ? cx : cx - w
        const y = cy - H_LABEL / 2
        const rect = { x1: x, y1: y, x2: x + w, y2: y + H_LABEL }
        if (!free(rect)) continue
        placed.push(rect)
        out.push({
          id: st.id,
          name,
          x,
          y: y + H_LABEL / 2,
          anchor: 'start',
          strong: activeStationIds.value.has(st.id),
          disabled: st.status === 0,
          leader: { x1: st.x, y1: st.y, x2: right ? x : x + w, y2: cy },
        })
        break outer
      }
    }
  }
  return out
})

/* ---------------- 样式辅助 ---------------- */
function lineOpacity(lineId) {
  if (!hasActive.value) return 1
  // 有方案时：所有底图线路都变淡（经过的线路留一点点轮廓），只有高亮段是实的
  return activeLineIds.value.has(lineId) ? 0.28 : 0.12
}
function stationRadius(st) {
  // 高亮不再放大圆点，保持原来的大小
  return st.transfer ? 4.4 : 3.2
}
function stationFill(st) {
  // 高亮时也保持白色圆点；停用站用浅灰底区分
  return st.status === 0 ? '#f3f4f6' : '#ffffff'
}
function stationStroke(st) {
  if (st.status === 0) return '#9ca3af'
  return st.transfer ? '#111827' : st.color
}
function stationDash(st) {
  return st.status === 0 ? '2.2 2' : undefined
}
function stationStrokeWidth(st) {
  if (activeStationIds.value.has(st.id)) return 2
  if (st.status === 0) return 1.7
  return st.transfer ? 1.7 : 1.3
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
  overflow: hidden;
}
.metro-map { width: 100%; height: 100%; flex: 1; min-height: 0; cursor: grab; user-select: none; }
.metro-map.dragging { cursor: grabbing; }
.map-tools {
  position: absolute;
  right: 10px;
  top: 10px;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}
.map-tools .el-button { margin-left: 0 !important; }
.map-tip {
  position: absolute;
  transform: translate(-50%, calc(-100% - 12px));
  background: rgba(17, 24, 39, 0.92);
  color: #fff;
  font-size: 12px;
  line-height: 1.35;
  padding: 8px 10px;
  border-radius: 6px;
  pointer-events: none;
  z-index: 3;
}
.map-tip-title {
  display: flex;
  align-items: center;
  gap: 6px;
  white-space: nowrap;
  font-weight: 600;
}
.map-tip-badge {
  display: inline-block;
  padding: 1px 6px;
  border-radius: 999px;
  background: #6b7280;
  color: #fff;
  font-size: 10px;
  line-height: 16px;
  font-weight: 500;
}
.map-tip-note { margin-top: 3px; color: #d1d5db; font-size: 11px; white-space: nowrap; }
.map-tip::after {
  content: '';
  position: absolute;
  left: 50%;
  bottom: -4px;
  width: 8px;
  height: 8px;
  background: rgba(17, 24, 39, 0.92);
  transform: translateX(-50%) rotate(45deg);
}
.label {
  font-size: 9.2px;
  fill: #4b5563;
  pointer-events: none;
  paint-order: stroke;
  stroke: #ffffff;
  stroke-width: 3;
  stroke-linejoin: round;
}
.label.strong { fill: #111827; font-weight: 700; font-size: 10.5px; }
.label.disabled { fill: #9ca3af; font-weight: 600; }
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
  flex-shrink: 0;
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
.legend-hint { margin-left: auto; font-size: 11px; color: #9ca3af; }
.legend-transfer {
  width: 11px; height: 11px; border-radius: 50%;
  border: 2px solid #111827; background: #fff; display: inline-block;
}
.legend-walk {
  width: 14px; height: 0; border-top: 3px dashed #d97706; display: inline-block;
}
.legend-disabled {
  width: 11px; height: 11px; border-radius: 50%;
  border: 1.5px dashed #9ca3af; background: #f3f4f6; display: inline-block;
}
</style>
