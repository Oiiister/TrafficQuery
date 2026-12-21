<template>
  <div>
    <div class="page-head">
      <div>
        <h2>换乘管理</h2>
        <p>维护同站换乘与出站虚拟换乘（如复兴路 ⇄ 紫阳湖）</p>
      </div>
      <el-button type="primary" @click="openCreate"><el-icon><Plus /></el-icon> 新增换乘</el-button>
    </div>

    <div class="card table-card">
      <el-table :data="rows" style="width: 100%">
        <template #empty>
          <el-empty description="暂无换乘数据" />
        </template>
        <el-table-column prop="from" label="下车/起点站" />
        <el-table-column prop="to" label="上车/终点站" />
        <el-table-column prop="walk" label="步行分钟" width="110" />
        <el-table-column label="类型" width="140">
          <template #default="{ row }">
            <el-tag :type="row.type === 1 ? 'warning' : 'success'" effect="light">
              {{ row.type === 1 ? '出站虚拟换乘' : '同站换乘' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button text type="danger" @click="remove(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog v-model="visible" title="新增换乘" width="480px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="下车/起点站">
          <el-select v-model="form.from" filterable placeholder="请选择" no-data-text="暂无站点数据">
            <el-option v-for="s in allStations" :key="s" :label="s" :value="s" />
          </el-select>
        </el-form-item>
        <el-form-item label="上车/终点站">
          <el-select v-model="form.to" filterable placeholder="请选择" no-data-text="暂无站点数据">
            <el-option v-for="s in allStations" :key="s" :label="s" :value="s" />
          </el-select>
        </el-form-item>
        <el-form-item label="步行分钟">
          <el-input-number v-model="form.walk" :min="0" :max="30" />
        </el-form-item>
        <el-form-item label="换乘类型">
          <el-radio-group v-model="form.type">
            <el-radio :value="0">同站换乘</el-radio>
            <el-radio :value="1">出站虚拟换乘</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="visible = false">取消</el-button>
        <el-button type="primary" @click="save">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'

// 换乘与站点数据待接入后端接口，先留空
const rows = ref([])
const allStations = ref([])

const visible = ref(false)
const form = reactive({ from: '', to: '', walk: 0, type: 0 })

function openCreate() {
  Object.assign(form, { from: '', to: '', walk: 0, type: 0 })
  visible.value = true
}

function save() {
  if (!form.from || !form.to) {
    ElMessage.warning('请选择两个站点')
    return
  }
  if (form.from === form.to && form.type === 1) {
    ElMessage.warning('出站换乘的两个站点不能相同')
    return
  }
  visible.value = false
  ElMessage.info('换乘保存接口尚未接入')
}

function remove() {
  ElMessageBox.confirm('确定删除这条换乘关系吗？', '提示', { type: 'warning' })
    .then(() => {
      ElMessage.info('换乘删除接口尚未接入')
    })
    .catch(() => {})
}
</script>

<style scoped>
.table-card { padding: 10px 14px; }
</style>
