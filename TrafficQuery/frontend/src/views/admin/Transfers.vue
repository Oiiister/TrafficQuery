<template>
  <div class="page-fill">
    <div class="page-head">
      <div class="head-actions">
        <el-input
          v-model="keyword"
          placeholder="搜索站点"
          clearable
          style="width: 220px"
          @keyup.enter="search"
          @clear="search"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-button @click="search">查询</el-button>
        <el-button :loading="loading" @click="load">刷新</el-button>
        <el-button type="primary" @click="openCreate">
          <el-icon><Plus /></el-icon> 新增换乘
        </el-button>
      </div>
    </div>

    <div class="card table-card" v-loading="loading">
      <div class="table-head">
        <span class="muted">共 {{ total }} 条换乘关系</span>
        <span class="muted">同站换乘由共线站点自动识别，这里维护出站虚拟换乘</span>
      </div>

      <el-table :data="rows" style="width: 100%">
        <template #empty>
          <el-empty description="暂无换乘数据" />
        </template>
        <el-table-column prop="transfer_id" label="编号" width="80" />
        <el-table-column prop="from_station_name" label="下车/起点站" min-width="160" />
        <el-table-column prop="to_station_name" label="上车/终点站" min-width="160" />
        <el-table-column prop="walk_minutes" label="步行分钟" width="110" align="center" />
        <el-table-column label="类型" width="150" align="center">
          <template #default>
            <el-tag type="warning" effect="plain">出站虚拟换乘</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160" align="center">
          <template #default="{ row }">
            <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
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
      v-model="visible"
      :title="editing ? '编辑换乘' : '新增换乘'"
      width="500px"
      destroy-on-close
    >
      <el-form :model="form" label-width="110px">
        <el-form-item label="下车/起点站" required>
          <el-select
            v-model="form.from_station_id"
            filterable
            :disabled="Boolean(editing)"
            placeholder="请选择站点"
            style="width: 100%"
          >
            <el-option
              v-for="s in stations"
              :key="s.station_id"
              :label="s.status === 1 ? s.station_name : `${s.station_name}（停用）`"
              :value="s.station_id"
              :disabled="s.status !== 1"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="上车/终点站" required>
          <el-select
            v-model="form.to_station_id"
            filterable
            :disabled="Boolean(editing)"
            placeholder="请选择站点"
            style="width: 100%"
          >
            <el-option
              v-for="s in stations"
              :key="s.station_id"
              :label="s.status === 1 ? s.station_name : `${s.station_name}（停用）`"
              :value="s.station_id"
              :disabled="s.status !== 1"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="步行分钟" required>
          <el-input-number
            v-model="form.walk_minutes"
            :min="1"
            :max="30"
            controls-position="right"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="换乘类型">
          <el-tag type="warning" effect="plain">出站虚拟换乘</el-tag>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  createTransfer,
  deleteTransfer,
  getAdminTransfers,
  getStations,
  updateTransfer,
} from '../../api/metro'

const rows = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const keyword = ref('')
const loading = ref(false)
const saving = ref(false)
const stations = ref([])

const visible = ref(false)
const editing = ref(null)
const form = reactive({
  from_station_id: null,
  to_station_id: null,
  walk_minutes: 5,
})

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
    const { data } = await getAdminTransfers(params)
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
  Object.assign(form, { from_station_id: null, to_station_id: null, walk_minutes: 5 })
  visible.value = true
}

function openEdit(row) {
  editing.value = row
  Object.assign(form, {
    from_station_id: row.from_station_id,
    to_station_id: row.to_station_id,
    walk_minutes: row.walk_minutes,
  })
  visible.value = true
}

async function save() {
  if (!form.from_station_id || !form.to_station_id) {
    ElMessage.warning('请选择两个站点')
    return
  }
  if (form.from_station_id === form.to_station_id) {
    ElMessage.warning('换乘的两个站点不能相同')
    return
  }
  if (form.walk_minutes == null || form.walk_minutes < 1) {
    ElMessage.warning('步行分钟至少为 1 分钟')
    return
  }

  saving.value = true
  try {
    if (editing.value) {
      await updateTransfer(editing.value.transfer_id, { walk_minutes: form.walk_minutes })
      ElMessage.success('换乘关系已更新')
    } else {
      await createTransfer({
        from_station_id: form.from_station_id,
        to_station_id: form.to_station_id,
        walk_minutes: form.walk_minutes,
        type: 1,
      })
      ElMessage.success('换乘关系已新增')
    }
    visible.value = false
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    saving.value = false
  }
}

async function remove(row) {
  try {
    await ElMessageBox.confirm(
      `确定删除“${row.from_station_name} ⇄ ${row.to_station_name}”这条出站换乘关系吗？`,
      '删除换乘关系',
      { type: 'warning', confirmButtonText: '确认删除' },
    )
  } catch {
    return
  }

  try {
    await deleteTransfer(row.transfer_id)
    ElMessage.success('换乘关系已删除')
    await load()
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
.table-card { padding: 10px 14px 14px; }
.table-head {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 6px 4px 12px;
  font-size: 13px;
}
.pager { display: flex; justify-content: center; padding: 18px 0 6px; flex-shrink: 0; }
</style>
