<template>
  <div>
    <div class="page-head">
      <div>
        <h2>站点管理</h2>
        <p>维护站点名称、所在区与经纬度</p>
      </div>
      <div class="head-actions">
        <el-input v-model="keyword" placeholder="搜索站名" clearable style="width: 220px">
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-button type="primary" @click="openCreate"><el-icon><Plus /></el-icon> 新增站点</el-button>
      </div>
    </div>

    <div class="card table-card">
      <el-table :data="filtered" style="width: 100%">
        <el-table-column prop="id" label="编号" width="80" />
        <el-table-column prop="name" label="站名" />
        <el-table-column prop="district" label="所在区" width="120" />
        <el-table-column prop="lat" label="纬度" width="120" />
        <el-table-column prop="lng" label="经度" width="120" />
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button text type="primary" @click="openEdit(row)">编辑</el-button>
            <el-button text type="danger" @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="visible" :title="editing ? '编辑站点' : '新增站点'" width="460px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="站名"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="所在区"><el-input v-model="form.district" /></el-form-item>
        <el-form-item label="纬度"><el-input v-model="form.lat" placeholder="30.5" /></el-form-item>
        <el-form-item label="经度"><el-input v-model="form.lng" placeholder="114.3" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { line2Stations } from '../../data/metro'

const keyword = ref('')
const visible = ref(false)
const editing = ref(null)

const rows = ref(
  line2Stations.slice(0, 14).map((name, index) => ({
    id: index + 1,
    name,
    district: index < 6 ? '黄陂区' : index < 10 ? '江汉区' : '武昌区',
    lat: (30.6 + index * 0.01).toFixed(4),
    lng: (114.2 + index * 0.01).toFixed(4),
  }))
)

const form = reactive({ name: '', district: '', lat: '', lng: '' })

const filtered = computed(() => rows.value.filter((row) => row.name.includes(keyword.value.trim())))

function openCreate() {
  editing.value = null
  Object.assign(form, { name: '', district: '', lat: '', lng: '' })
  visible.value = true
}

function openEdit(row) {
  editing.value = row
  Object.assign(form, row)
  visible.value = true
}

function save() {
  if (!form.name.trim()) {
    ElMessage.warning('请填写站名')
    return
  }
  if (editing.value) Object.assign(editing.value, { ...form })
  else rows.value.push({ id: rows.value.length + 1, ...form })
  visible.value = false
  ElMessage.success('保存成功（演示）')
}

function remove(row) {
  ElMessageBox.confirm('确定删除站点 ' + row.name + ' 吗？', '提示', { type: 'warning' })
    .then(() => {
      rows.value = rows.value.filter((item) => item.id !== row.id)
      ElMessage.success('已删除（演示）')
    })
    .catch(() => {})
}
</script>

<style scoped>
.table-card { padding: 10px 14px; }
.head-actions { display: flex; gap: 10px; }
</style>
