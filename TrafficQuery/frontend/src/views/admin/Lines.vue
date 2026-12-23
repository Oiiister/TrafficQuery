<template>
  <div class="page-fill">
    <div class="page-head">
      <div class="head-actions">
        <el-input
          v-model="keyword"
          placeholder="搜索线路名称"
          clearable
          style="width: 220px"
          @keyup.enter="search"
          @clear="search"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="statusFilter" clearable placeholder="全部状态" style="width: 130px" @change="search">
          <el-option label="运营中" :value="1" />
          <el-option label="已停运" :value="0" />
        </el-select>
        <el-button @click="search">查询</el-button>
        <el-button :loading="loading" @click="load">刷新</el-button>
        <el-button @click="downloadTemplate">下载模板</el-button>
        <el-button :loading="importing" @click="chooseImportFile">导入线路</el-button>
        <input
          ref="fileInput"
          class="file-input"
          type="file"
          accept=".csv,.xlsx"
          @change="handleImportFile"
        />
        <el-button type="primary" @click="openCreate">
          <el-icon><Plus /></el-icon> 新增线路
        </el-button>
      </div>
    </div>

    <div class="card table-card" v-loading="loading">
      <div class="table-head">
        <span class="muted">共 {{ total }} 条线路</span>
        <span class="muted">导入文件支持 CSV / XLSX，一次导入一条完整线路</span>
      </div>

      <el-table :data="rows" style="width: 100%">
        <template #empty>
          <el-empty description="暂无线路数据" />
        </template>
        <el-table-column prop="line_id" label="编号" width="80" />
        <el-table-column label="线路" min-width="150">
          <template #default="{ row }">
            <span class="line-dot" :style="{ background: row.color || '#1677ff' }"></span>
            {{ row.line_name }}
          </template>
        </el-table-column>
        <el-table-column label="运营单位" min-width="130">
          <template #default="{ row }">{{ row.operator || '—' }}</template>
        </el-table-column>
        <el-table-column label="首班" width="90" align="center">
          <template #default="{ row }">{{ formatTime(row.first_time) }}</template>
        </el-table-column>
        <el-table-column label="末班" width="90" align="center">
          <template #default="{ row }">{{ formatTime(row.last_time) }}</template>
        </el-table-column>
        <el-table-column prop="station_count" label="站数" width="80" align="center" />
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'">
              {{ row.status === 1 ? '运营中' : '已停运' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="330" align="center">
          <template #default="{ row }">
            <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button text @click="openAssign(row)">分配站点</el-button>
            <el-button
              text
              :type="row.status === 1 ? 'warning' : 'success'"
              @click="toggle(row)"
            >
              {{ row.status === 1 ? '停运' : '启用' }}
            </el-button>
            <el-button text type="danger" @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div v-if="total > pageSize" class="pager">
        <el-pagination
          v-model:current-page="page"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next, jumper"
          background
          @current-change="load"
        />
      </div>
    </div>

    <el-dialog
      v-model="formVisible"
      :title="editing ? '编辑线路' : '新增线路'"
      width="520px"
      destroy-on-close
    >
      <el-form :model="form" label-width="90px">
        <el-form-item label="线路名称" required>
          <el-input v-model="form.line_name" maxlength="50" placeholder="如 12号线" />
        </el-form-item>
        <el-form-item label="线路颜色">
          <el-color-picker v-model="form.color" />
        </el-form-item>
        <el-form-item label="运营单位">
          <el-input v-model="form.operator" maxlength="50" placeholder="如 武汉地铁" />
        </el-form-item>
        <el-form-item label="首班时间">
          <el-time-picker
            v-model="form.first_time"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="06:00"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="末班时间">
          <el-time-picker
            v-model="form.last_time"
            format="HH:mm"
            value-format="HH:mm"
            placeholder="23:00"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="线路状态">
          <el-select v-model="form.status" style="width: 100%">
            <el-option label="运营中" :value="1" />
            <el-option label="已停运" :value="0" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="orderVisible"
      :title="`分配站点 · ${currentLine?.line_name || ''}`"
      width="760px"
      destroy-on-close
    >
      <div class="order-toolbar">
        <el-select
          v-model="stationToAdd"
          filterable
          placeholder="选择要添加的站点"
          style="width: 300px"
        >
          <el-option
            v-for="s in availableStations"
            :key="s.station_id"
            :label="s.status === 1 ? s.station_name : `${s.station_name}（停用）`"
            :value="s.station_id"
          />
        </el-select>
        <el-button type="primary" @click="addStation">添加站点</el-button>
        <span class="muted order-count">当前 {{ orderedStations.length }} 站</span>
      </div>

      <div v-if="orderedStations.length" class="order-list">
        <div v-for="(station, index) in orderedStations" :key="station.station_id" class="order-row">
          <span class="order-index">{{ index + 1 }}</span>
          <span class="order-name">
            {{ station.station_name }}
            <el-tag v-if="station.status !== 1" type="info" size="small">停用</el-tag>
          </span>
          <div class="order-actions">
            <el-button text :disabled="index === 0" @click="moveStation(index, -1)">上移</el-button>
            <el-button text :disabled="index === orderedStations.length - 1" @click="moveStation(index, 1)">下移</el-button>
            <el-button text type="danger" @click="removeStation(index)">移除</el-button>
          </div>
        </div>
      </div>
      <el-empty v-else description="请添加线路站点" :image-size="72" />

      <template #footer>
        <el-button @click="orderVisible = false">取消</el-button>
        <el-button type="primary" :loading="savingOrder" @click="saveOrder">保存站序</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  createLine,
  deleteLine,
  getAdminLines,
  getLineImportTemplate,
  getLineStations,
  getStations,
  importLine,
  saveLineStations,
  setLineStatus,
  updateLine,
} from '../../api/metro'

const rows = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const keyword = ref('')
const statusFilter = ref(null)
const loading = ref(false)
const importing = ref(false)
const saving = ref(false)
const savingOrder = ref(false)

const stations = ref([])
const fileInput = ref(null)

const formVisible = ref(false)
const editing = ref(null)
const form = reactive({
  line_name: '',
  color: '#1677ff',
  operator: '',
  first_time: '',
  last_time: '',
  status: 1,
})

const orderVisible = ref(false)
const currentLine = ref(null)
const orderedStations = ref([])
const stationToAdd = ref(null)

const availableStations = computed(() => {
  const selected = new Set(orderedStations.value.map((item) => item.station_id))
  return stations.value.filter((station) => !selected.has(station.station_id))
})

function formatTime(value) {
  if (!value) return '—'
  return String(value).slice(0, 5)
}

async function loadStations() {
  try {
    const { data } = await getStations()
    stations.value = data || []
  } catch {
    stations.value = []
  }
}

async function load() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (keyword.value.trim()) params.keyword = keyword.value.trim()
    if (statusFilter.value != null) params.status = statusFilter.value
    const { data } = await getAdminLines(params)
    rows.value = data.items || []
    total.value = data.total || 0
    if (rows.value.length === 0 && page.value > 1 && total.value > 0) {
      page.value -= 1
      await load()
    }
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  load()
}

function openCreate() {
  editing.value = null
  Object.assign(form, {
    line_name: '',
    color: '#1677ff',
    operator: '武汉地铁',
    first_time: '06:00',
    last_time: '23:00',
    status: 1,
  })
  formVisible.value = true
}

function openEdit(row) {
  editing.value = row
  Object.assign(form, {
    line_name: row.line_name,
    color: row.color || '#1677ff',
    operator: row.operator || '',
    first_time: row.first_time ? formatTime(row.first_time) : '',
    last_time: row.last_time ? formatTime(row.last_time) : '',
    status: row.status,
  })
  formVisible.value = true
}

async function save() {
  const lineName = form.line_name.trim()
  if (!lineName) {
    ElMessage.warning('请填写线路名称')
    return
  }

  saving.value = true
  try {
    const payload = {
      line_name: lineName,
      color: form.color || null,
      operator: form.operator.trim() || null,
      first_time: form.first_time || null,
      last_time: form.last_time || null,
      status: form.status,
    }
    if (editing.value) {
      await updateLine(editing.value.line_id, payload)
      ElMessage.success('线路已更新')
    } else {
      await createLine(payload)
      ElMessage.success('线路已新增，可继续分配站点')
    }
    formVisible.value = false
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    saving.value = false
  }
}

async function toggle(row) {
  const nextStatus = row.status === 1 ? 0 : 1
  const action = nextStatus === 1 ? '启用' : '停运'
  try {
    await ElMessageBox.confirm(
      `确定${action}线路“${row.line_name}”吗？${nextStatus === 0 ? '停运后该线路将不再参与用户查询。' : ''}`,
      `${action}线路`,
      { type: 'warning' },
    )
  } catch {
    return
  }
  try {
    await setLineStatus(row.line_id, nextStatus)
    ElMessage.success(`线路已${action}`)
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(
      `确定删除线路“${row.line_name}”吗？删除后该线路的站序也会一并删除。`,
      '删除线路',
      { type: 'warning', confirmButtonText: '确认删除' },
    )
  } catch {
    return
  }
  try {
    await deleteLine(row.line_id)
    ElMessage.success('线路已删除')
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  }
}

async function openAssign(row) {
  currentLine.value = row
  stationToAdd.value = null
  orderVisible.value = true
  try {
    // 导入线路会新建站点，打开分配弹窗前刷新一次站点缓存，避免只显示站点编号。
    await loadStations()
    const { data } = await getLineStations(row.line_id)
    const byId = new Map(stations.value.map((station) => [station.station_id, station]))
    orderedStations.value = (data.station_ids || []).map(
      (id) => byId.get(id) || { station_id: id, station_name: `站点 #${id}`, status: 1 },
    )
  } catch {
    orderedStations.value = []
  }
}

function addStation() {
  if (!stationToAdd.value) return
  const station = stations.value.find((item) => item.station_id === stationToAdd.value)
  if (!station) return
  orderedStations.value.push(station)
  stationToAdd.value = null
}

function moveStation(index, offset) {
  const target = index + offset
  if (target < 0 || target >= orderedStations.value.length) return
  const next = [...orderedStations.value]
  ;[next[index], next[target]] = [next[target], next[index]]
  orderedStations.value = next
}

function removeStation(index) {
  orderedStations.value.splice(index, 1)
}

async function saveOrder() {
  if (orderedStations.value.length === 0) {
    ElMessage.warning('线路至少需要一个站点')
    return
  }
  savingOrder.value = true
  try {
    await saveLineStations(
      currentLine.value.line_id,
      orderedStations.value.map((station) => station.station_id),
    )
    ElMessage.success('站序已保存')
    orderVisible.value = false
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    savingOrder.value = false
  }
}

function chooseImportFile() {
  fileInput.value?.click()
}

async function handleImportFile(event) {
  const file = event.target.files?.[0]
  if (!file) return
  importing.value = true
  try {
    const formData = new FormData()
    formData.append('file', file)
    const { data } = await importLine(formData)
    const message = `已导入“${data.line_name}”，共 ${data.station_count} 站`
    if (data.created_station_count || data.reused_station_count) {
      ElMessage.success(
        `${message}（新建站点 ${data.created_station_count} 个，复用站点 ${data.reused_station_count} 个）`,
      )
    } else {
      ElMessage.success(message)
    }
    await Promise.all([loadStations(), load()])
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    importing.value = false
    event.target.value = ''
  }
}

async function downloadTemplate() {
  try {
    const { data } = await getLineImportTemplate()
    const url = URL.createObjectURL(new Blob([data], { type: 'text/csv;charset=utf-8' }))
    const link = document.createElement('a')
    link.href = url
    link.download = 'line_import_template.csv'
    link.click()
    URL.revokeObjectURL(url)
  } catch {
    // 错误提示由 axios 拦截器统一处理
  }
}

onMounted(async () => {
  await loadStations()
  await load()
})
</script>

<style scoped>
.head-actions { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.file-input { display: none; }
.table-card { padding: 10px 14px 14px; }
.table-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 6px 4px 12px;
  font-size: 13px;
}
.line-dot {
  display: inline-block;
  width: 9px;
  height: 9px;
  border-radius: 50%;
  margin-right: 8px;
}
.order-toolbar { display: flex; align-items: center; gap: 10px; margin-bottom: 14px; }
.order-count { margin-left: auto; }
.order-list { display: flex; flex-direction: column; gap: 6px; max-height: 420px; overflow-y: auto; }
.order-row {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 7px 10px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: #fafafa;
}
.order-index {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: #e8f1ff;
  color: #1677ff;
  font-size: 12px;
  font-weight: 600;
  flex-shrink: 0;
}
.order-name { flex: 1; display: flex; align-items: center; gap: 6px; }
.order-actions { display: flex; align-items: center; gap: 2px; }
.pager { display: flex; justify-content: center; padding: 18px 0 6px; flex-shrink: 0; }
</style>
