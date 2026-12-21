<template>
  <div>
    <div class="page-head">
      <div>
        <h2>线路管理</h2>
        <p>维护线路信息、分配站点并调整站序</p>
      </div>
      <el-button type="primary" @click="openCreate"><el-icon><Plus /></el-icon> 新增线路</el-button>
    </div>

    <div class="card table-card">
      <el-table :data="rows" style="width: 100%">
        <el-table-column prop="id" label="编号" width="70" />
        <el-table-column label="线路" width="130">
          <template #default="{ row }">
            <span class="line-dot" :style="{ background: row.color }"></span>{{ row.name }}
          </template>
        </el-table-column>
        <el-table-column prop="first" label="首班" width="90" />
        <el-table-column prop="last" label="末班" width="90" />
        <el-table-column prop="stationCount" label="站数" width="80" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'">{{ row.status === 1 ? '运营中' : '停运' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250">
          <template #default="{ row }">
            <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button text @click="openTransfer(row)">分配站点</el-button>
            <el-button text type="danger" @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="dialogVisible" :title="editing ? '编辑线路' : '新增线路'" width="460px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="线路名称"><el-input v-model="form.name" placeholder="如 2号线" /></el-form-item>
        <el-form-item label="线路颜色"><el-color-picker v-model="form.color" /></el-form-item>
        <el-form-item label="首班时间"><el-time-picker v-model="form.first" format="HH:mm" value-format="HH:mm" placeholder="06:00" /></el-form-item>
        <el-form-item label="末班时间"><el-time-picker v-model="form.last" format="HH:mm" value-format="HH:mm" placeholder="23:00" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="transferVisible" :title="'分配站点 · ' + (currentLine?.name || '')" width="720px">
      <div class="transfer-tip">左侧为全部站点，右侧为线路经停站；保存后按右侧顺序生成站序。</div>
      <el-transfer
        v-model="selectedStations"
        :data="transferData"
        filterable
        filter-placeholder="搜索站点"
        :titles="['全部站点', '线路经停站']"
      />
      <template #footer>
        <el-button @click="transferVisible = false">取消</el-button>
        <el-button type="primary" @click="saveTransfer">保存站序</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { allStations, lineStations, lines } from '../../data/metro'

const rows = ref(lines.map((item) => ({ ...item })))
const dialogVisible = ref(false)
const transferVisible = ref(false)
const editing = ref(null)
const currentLine = ref(null)
const selectedStations = ref([])

const form = reactive({ name: '', color: '#1677ff', first: '06:00', last: '23:00' })

const transferData = computed(() =>
  allStations.map((station) => ({ key: station, label: station }))
)

function openCreate() {
  editing.value = null
  Object.assign(form, { name: '', color: '#1677ff', first: '06:00', last: '23:00' })
  dialogVisible.value = true
}

function openEdit(row) {
  editing.value = row
  Object.assign(form, { name: row.name, color: row.color, first: row.first, last: row.last })
  dialogVisible.value = true
}

function save() {
  if (!form.name.trim()) {
    ElMessage.warning('请填写线路名称')
    return
  }
  if (editing.value) {
    Object.assign(editing.value, { ...form })
  } else {
    rows.value.push({
      id: rows.value.length + 1,
      name: form.name,
      color: form.color,
      first: form.first,
      last: form.last,
      stationCount: 0,
      status: 1,
    })
  }
  dialogVisible.value = false
  ElMessage.success('保存成功（演示）')
}

function remove(row) {
  ElMessageBox.confirm('确定删除 ' + row.name + ' 吗？', '提示', { type: 'warning' })
    .then(() => {
      rows.value = rows.value.filter((item) => item.id !== row.id)
      ElMessage.success('已删除（演示）')
    })
    .catch(() => {})
}

function openTransfer(row) {
  currentLine.value = row
  selectedStations.value = [...(lineStations[row.id] || [])]
  transferVisible.value = true
}

function saveTransfer() {
  if (currentLine.value) currentLine.value.stationCount = selectedStations.value.length
  transferVisible.value = false
  ElMessage.success('站序已保存（演示）')
}
</script>

<style scoped>
.table-card { padding: 10px 14px; }
.line-dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 8px; }
.transfer-tip { color: var(--muted); font-size: 12px; margin-bottom: 12px; }
</style>
