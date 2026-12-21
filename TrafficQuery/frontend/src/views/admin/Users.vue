<template>
  <div>
    <div class="page-head">
      <div>
        <h2>用户管理</h2>
        <p>查看用户、禁用账号、重置密码</p>
      </div>
      <el-input v-model="keyword" placeholder="搜索用户名" clearable style="width: 240px">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
    </div>

    <div class="card table-card">
      <el-table :data="filtered" style="width: 100%">
        <template #empty>
          <el-empty description="暂无用户数据" />
        </template>
        <el-table-column prop="id" label="编号" width="80" />
        <el-table-column prop="username" label="用户名" />
        <el-table-column label="角色" width="110">
          <template #default="{ row }">
            <el-tag :type="row.role === 1 ? 'danger' : 'primary'" effect="light">
              {{ row.role === 1 ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 0 ? 'success' : 'info'">
              {{ row.status === 0 ? '正常' : '已禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created" label="注册时间" width="180" />
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button text type="primary" @click="toggle(row)">{{ row.status === 0 ? '禁用' : '启用' }}</el-button>
            <el-button text @click="reset(row)">重置密码</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { ElMessage } from 'element-plus'

const keyword = ref('')

// 用户数据待接入后端接口，先留空
const users = ref([])

const filtered = computed(() => {
  const kw = keyword.value.trim()
  if (!kw) return users.value
  return users.value.filter((u) => u.username.includes(kw))
})

function toggle(row) {
  ElMessage.info('用户状态修改接口尚未接入')
}

function reset(row) {
  ElMessage.info('重置 ' + row.username + ' 密码的接口尚未接入')
}
</script>

<style scoped>
.table-card { padding: 10px 14px; }
</style>
