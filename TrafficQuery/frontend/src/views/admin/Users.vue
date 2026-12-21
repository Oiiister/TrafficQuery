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
const users = ref([
  { id: 1, username: 'admin', role: 1, status: 0, created: '2026-12-21 13:18' },
  { id: 2, username: 'zhangsan', role: 0, status: 0, created: '2026-12-20 10:22' },
  { id: 3, username: 'lisi', role: 0, status: 0, created: '2026-12-19 16:40' },
  { id: 4, username: 'wangwu', role: 0, status: 1, created: '2026-12-18 09:15' },
  { id: 5, username: 'testuser', role: 0, status: 0, created: '2026-12-17 20:06' },
])

const filtered = computed(() =>
  users.value.filter((u) => u.username.includes(keyword.value.trim()))
)

function toggle(row) {
  row.status = row.status === 0 ? 1 : 0
  ElMessage.success(row.status === 0 ? '已启用（演示）' : '已禁用（演示）')
}

function reset(row) {
  ElMessage.info('重置 ' + row.username + ' 密码（接口待接入）')
}
</script>

<style scoped>
.table-card { padding: 10px 14px; }
</style>
