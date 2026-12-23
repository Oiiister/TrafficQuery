<template>
  <div class="page-fill">
    <div class="page-head">
      <div class="head-actions">
        <el-input
          v-model="keyword"
          placeholder="搜索用户名或手机号"
          clearable
          style="width: 230px"
          @keyup.enter="search"
          @clear="search"
        >
          <template #prefix><el-icon><Search /></el-icon></template>
        </el-input>
        <el-select v-model="statusFilter" clearable placeholder="全部状态" style="width: 130px" @change="search">
          <el-option label="正常" :value="0" />
          <el-option label="已禁用" :value="1" />
        </el-select>
        <el-select v-model="roleFilter" clearable placeholder="全部角色" style="width: 130px" @change="search">
          <el-option label="普通用户" :value="0" />
          <el-option label="管理员" :value="1" />
        </el-select>
        <el-button @click="search">查询</el-button>
        <el-button :loading="loading" @click="load">刷新</el-button>
      </div>
    </div>

    <div class="card table-card" v-loading="loading">
      <div class="table-head">
        <span class="muted">共 {{ total }} 个用户</span>
        <span class="muted">禁用后用户将无法继续登录或访问系统</span>
      </div>

      <el-table :data="rows" style="width: 100%">
        <template #empty>
          <el-empty description="暂无用户数据" />
        </template>
        <el-table-column prop="user_id" label="编号" width="80" />
        <el-table-column prop="username" label="用户名" min-width="160" />
        <el-table-column label="角色" width="110" align="center">
          <template #default="{ row }">
            <el-tag :type="row.role === 1 ? 'danger' : 'primary'" effect="light">
              {{ row.role === 1 ? '管理员' : '普通用户' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 0 ? 'success' : 'info'">
              {{ row.status === 0 ? '正常' : '已禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="手机号" min-width="140">
          <template #default="{ row }">{{ row.phone || '—' }}</template>
        </el-table-column>
        <el-table-column label="注册时间" width="180" align="center">
          <template #default="{ row }">{{ formatTime(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="210" align="center">
          <template #default="{ row }">
            <el-button
              text
              :type="row.status === 0 ? 'warning' : 'success'"
              :disabled="row.user_id === currentUserId && row.status === 0"
              :loading="busyId === row.user_id"
              @click="toggle(row)"
            >
              {{ row.status === 0 ? '禁用' : '启用' }}
            </el-button>
            <el-button text type="primary" @click="openReset(row)">重置密码</el-button>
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

    <el-dialog v-model="resetVisible" title="重置用户密码" width="460px" destroy-on-close>
      <el-form :model="resetForm" label-width="100px">
        <el-form-item label="用户">
          <el-input :model-value="resetTarget?.username || ''" disabled />
        </el-form-item>
        <el-form-item label="新密码" required>
          <el-input v-model="resetForm.password" type="password" show-password maxlength="72" />
        </el-form-item>
        <el-form-item label="确认密码" required>
          <el-input v-model="resetForm.confirm" type="password" show-password maxlength="72" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="resetVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveReset">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getAdminUsers, resetUserPassword, setUserStatus } from '../../api/metro'
import { useAuthStore } from '../../stores/auth'

const auth = useAuthStore()
const currentUserId = computed(() => auth.user?.user_id || null)

const rows = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 10
const keyword = ref('')
const statusFilter = ref(null)
const roleFilter = ref(null)
const loading = ref(false)
const saving = ref(false)
const busyId = ref(null)

const resetVisible = ref(false)
const resetTarget = ref(null)
const resetForm = reactive({ password: '', confirm: '' })

function formatTime(value) {
  if (!value) return '—'
  return String(value).replace('T', ' ').slice(0, 19)
}

async function load() {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize }
    if (keyword.value.trim()) params.keyword = keyword.value.trim()
    if (statusFilter.value != null) params.status = statusFilter.value
    if (roleFilter.value != null) params.role = roleFilter.value
    const { data } = await getAdminUsers(params)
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

async function toggle(row) {
  const nextStatus = row.status === 0 ? 1 : 0
  const action = nextStatus === 1 ? '禁用' : '启用'
  const message =
    nextStatus === 1
      ? `确定禁用用户“${row.username}”吗？禁用后该用户将无法登录或继续访问系统。`
      : `确定启用用户“${row.username}”吗？`

  try {
    await ElMessageBox.confirm(message, `${action}用户`, { type: 'warning' })
  } catch {
    return
  }

  busyId.value = row.user_id
  try {
    await setUserStatus(row.user_id, nextStatus)
    ElMessage.success(`已${action}`)
    await load()
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    busyId.value = null
  }
}

function openReset(row) {
  resetTarget.value = row
  resetForm.password = ''
  resetForm.confirm = ''
  resetVisible.value = true
}

async function saveReset() {
  const password = resetForm.password.trim()
  if (password.length < 6) {
    ElMessage.warning('新密码至少需要 6 位')
    return
  }
  if (password !== resetForm.confirm.trim()) {
    ElMessage.warning('两次输入的密码不一致')
    return
  }

  saving.value = true
  try {
    await resetUserPassword(resetTarget.value.user_id, password)
    ElMessage.success('密码已重置')
    resetVisible.value = false
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    saving.value = false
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
.pager { display: flex; justify-content: center; padding: 18px 0 6px; flex-shrink: 0; }
</style>
