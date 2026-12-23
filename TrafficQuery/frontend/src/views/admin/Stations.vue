<template>
  <div class="page-fill">
    <div class="page-head">
      <div class="head-actions">
        <el-input v-model="keyword" placeholder="搜索站名" clearable style="width: 220px">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="statusFilter" clearable placeholder="全部状态" style="width: 130px">
          <el-option label="启用" :value="1" />
          <el-option label="停用" :value="0" />
        </el-select>
        <el-button :loading="loading" @click="load">刷新</el-button>
        <el-button type="primary" @click="openCreate">
          <el-icon><Plus /></el-icon> 新增站点
        </el-button>
      </div>
    </div>

    <div class="card table-card" v-loading="loading">
      <div class="table-head">
        <span class="muted">共 {{ filtered.length }} 个站点</span>
        <span class="muted">停用站仍可经过及作为起终点，但不能中途换乘</span>
      </div>

      <el-table :data="pagedRows" style="width: 100%">
        <template #empty>
          <el-empty description="暂无站点数据" />
        </template>

        <el-table-column prop="station_id" label="编号" width="80" />
        <el-table-column prop="station_name" label="站名" min-width="140" />
        <el-table-column prop="district" label="所在区" width="110">
          <template #default="{ row }">{{ row.district || '—' }}</template>
        </el-table-column>
        <el-table-column label="经过线路" min-width="220">
          <template #header>
            <span class="line-column-label">经过线路</span>
          </template>
          <template #default="{ row }">
            <div v-if="row.lines?.length" class="line-list line-column-label">
              <el-tag v-for="name in row.lines" :key="name" size="small" effect="plain" :disable-transitions="true">
                {{ name }}
              </el-tag>
            </div>
            <span v-else class="muted line-column-label">未分配线路</span>
          </template>
        </el-table-column>
        <el-table-column label="坐标" min-width="170">
          <template #default="{ row }">
            <span class="coord">{{ coordinates(row) }}</span>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'">
              {{ row.status === 1 ? '启用' : '停用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="230" align="center">
          <template #default="{ row }">
            <el-button
              text
              :type="row.status === 1 ? 'warning' : 'success'"
              :loading="busyId === row.station_id"
              @click="toggle(row)"
            >
              {{ row.status === 1 ? '停用' : '启用' }}
            </el-button>
            <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button
              text
              type="danger"
              :loading="busyId === row.station_id"
              @click="remove(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div v-if="filtered.length > pageSize" class="pager">
        <el-pagination
          v-model:current-page="page"
          :page-size="pageSize"
          :total="filtered.length"
          layout="total, prev, pager, next, jumper"
          background
        />
      </div>
    </div>

    <el-dialog
      v-model="visible"
      :title="editing ? '编辑站点' : '新增站点'"
      width="520px"
      destroy-on-close
    >
      <el-form :model="form" label-width="82px">
        <el-form-item label="站名" required>
          <el-input v-model="form.station_name" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="所在区">
          <el-input v-model="form.district" maxlength="30" placeholder="选填" />
        </el-form-item>
        <el-form-item label="纬度">
          <el-input-number
            v-model="form.lat"
            :min="-90"
            :max="90"
            :precision="6"
            :step="0.01"
            controls-position="right"
            placeholder="选填，例如 30.592800"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="经度">
          <el-input-number
            v-model="form.lng"
            :min="-180"
            :max="180"
            :precision="6"
            :step="0.01"
            controls-position="right"
            placeholder="选填，例如 114.305500"
            style="width: 100%"
          />
        </el-form-item>
        <div v-if="editing" class="status-tip">
          站点编号 {{ editing.station_id }} 不变；停用、启用请使用列表中的状态按钮。
        </div>
      </el-form>
      <template #footer>
        <el-button @click="visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  createStation,
  deleteStation,
  getAdminStations,
  setStationStatus,
  updateStation,
} from '../../api/metro'

const rows = ref([])
const keyword = ref('')
const statusFilter = ref(null)
const loading = ref(false)
const saving = ref(false)
const busyId = ref(null)
const visible = ref(false)
const editing = ref(null)
const page = ref(1)
const pageSize = 10

const form = reactive({
  station_name: '',
  district: '',
  lat: null,
  lng: null,
})

const filtered = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  return rows.value.filter((row) => {
    const nameMatched = !kw || row.station_name.toLowerCase().includes(kw)
    const statusMatched = statusFilter.value == null || row.status === statusFilter.value
    return nameMatched && statusMatched
  })
})

const pagedRows = computed(() => {
  const start = (page.value - 1) * pageSize
  return filtered.value.slice(start, start + pageSize)
})

watch([keyword, statusFilter], () => {
  page.value = 1
})

function coordinates(row) {
  if (row.lat == null || row.lng == null) return '—'
  return `${Number(row.lat).toFixed(6)}, ${Number(row.lng).toFixed(6)}`
}

async function load() {
  loading.value = true
  try {
    const { data } = await getAdminStations()
    rows.value = data || []
    const maxPage = Math.max(1, Math.ceil(filtered.value.length / pageSize))
    if (page.value > maxPage) page.value = maxPage
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editing.value = null
  Object.assign(form, { station_name: '', district: '', lat: null, lng: null })
  visible.value = true
}

function openEdit(row) {
  editing.value = row
  Object.assign(form, {
    station_name: row.station_name,
    district: row.district || '',
    lat: row.lat,
    lng: row.lng,
  })
  visible.value = true
}

async function save() {
  const stationName = form.station_name.trim()
  if (!stationName) {
    ElMessage.warning('请填写站名')
    return
  }

  const payload = {
    station_name: stationName,
    district: form.district.trim() || null,
    lat: form.lat ?? null,
    lng: form.lng ?? null,
  }

  saving.value = true
  try {
    if (editing.value) {
      await updateStation(editing.value.station_id, payload)
      ElMessage.success('站点已更新')
    } else {
      await createStation(payload)
      ElMessage.success('站点已新增，分配到线路后进入查询网络')
    }
    visible.value = false
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    saving.value = false
  }
}

async function toggle(row) {
  const nextStatus = row.status === 1 ? 0 : 1
  const action = nextStatus === 0 ? '停用' : '启用'
  const message =
    nextStatus === 0
      ? `确定停用“${row.station_name}”吗？停用后仍可乘车经过和作为起终点，但不能在该站换乘。`
      : `确定启用“${row.station_name}”吗？启用后将恢复该站的换乘能力。`

  try {
    await ElMessageBox.confirm(message, `${action}站点`, { type: 'warning' })
  } catch {
    return
  }

  busyId.value = row.station_id
  try {
    await setStationStatus(row.station_id, nextStatus)
    ElMessage.success(`已${action}`)
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    busyId.value = null
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(
      `确定删除“${row.station_name}”吗？删除会同时移除它的线路站序和换乘关系，线路相邻站将重新连接；历史记录和收藏中的方案快照仍会保留。`,
      '删除站点',
      { type: 'warning', confirmButtonText: '确认删除' },
    )
  } catch {
    return
  }

  busyId.value = row.station_id
  try {
    await deleteStation(row.station_id)
    ElMessage.success('站点已删除')
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    busyId.value = null
  }
}

onMounted(load)
</script>

<style scoped>
.head-actions { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.table-card { padding: 10px 14px 14px; }
.table-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 6px 4px 12px;
  font-size: 13px;
}
.line-list { display: flex; flex-wrap: wrap; gap: 6px; }
.line-column-label { margin-left: 56px; }
.coord { font-variant-numeric: tabular-nums; font-size: 12px; color: #4b5563; }
.status-tip {
  margin: 4px 0 0 82px;
  padding: 9px 11px;  
  border-radius: 8px;
  color: #6b7280;
  background: #f8fafc;
  font-size: 12px;
  line-height: 1.6;
}
.pager { display: flex; justify-content: center; padding: 18px 0 6px; flex-shrink: 0; }
</style>
