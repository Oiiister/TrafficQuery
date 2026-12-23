<template>
  <div class="page-fill">
    <div class="profile-grid">
      <div class="card profile-card">
        <el-avatar :size="72" class="avatar">{{ initial }}</el-avatar>
        <h3>{{ user?.username }}</h3>
        <el-tag :type="user?.role === 1 ? 'danger' : 'primary'" effect="light">
          {{ user?.role === 1 ? '管理员' : '普通用户' }}
        </el-tag>
        <div class="meta">注册时间：{{ formatTime(user?.created_at) }}</div>
      </div>

      <div class="card info-card">
        <div class="card-title">账号信息</div>
        <el-form label-width="90px">
          <el-form-item label="用户编号">
            <el-input :model-value="user?.user_id" disabled />
          </el-form-item>
          <el-form-item label="用户名">
            <el-input :model-value="user?.username" disabled />
          </el-form-item>
          <el-form-item label="手机号">
            <el-input :model-value="user?.phone || '未填写'" disabled />
          </el-form-item>
          <el-form-item label="账号状态">
            <el-tag :type="user?.status === 0 ? 'success' : 'danger'">
              {{ user?.status === 0 ? '正常' : '已禁用' }}
            </el-tag>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" plain @click="openPassword">修改密码</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>

    <el-dialog v-model="passwordVisible" title="修改密码" width="440px" destroy-on-close>
      <el-form :model="passwordForm" label-width="110px">
        <el-form-item label="当前密码" required>
          <el-input v-model="passwordForm.current" type="password" show-password maxlength="72" />
        </el-form-item>
        <el-form-item label="新密码" required>
          <el-input v-model="passwordForm.new" type="password" show-password maxlength="72" />
        </el-form-item>
        <el-form-item label="确认新密码" required>
          <el-input v-model="passwordForm.confirm" type="password" show-password maxlength="72" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="passwordVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="savePassword">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { changeOwnPassword } from '../api/metro'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const passwordVisible = ref(false)
const saving = ref(false)
const passwordForm = reactive({ current: '', new: '', confirm: '' })
const user = computed(() => auth.user)
const initial = computed(() => (user.value?.username || 'U').slice(0, 1).toUpperCase())

function formatTime(value) {
  if (!value) return '-'
  return String(value).replace('T', ' ').slice(0, 19)
}

function openPassword() {
  Object.assign(passwordForm, { current: '', new: '', confirm: '' })
  passwordVisible.value = true
}

async function savePassword() {
  if (!passwordForm.current.trim()) {
    ElMessage.warning('请输入当前密码')
    return
  }
  const nextPassword = passwordForm.new.trim()
  if (nextPassword.length < 6) {
    ElMessage.warning('新密码至少需要 6 位')
    return
  }
  if (nextPassword !== passwordForm.confirm.trim()) {
    ElMessage.warning('两次输入的新密码不一致')
    return
  }

  saving.value = true
  try {
    await changeOwnPassword({
      current_password: passwordForm.current,
      new_password: nextPassword,
    })
    ElMessage.success('密码修改成功')
    passwordVisible.value = false
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.profile-grid { flex: 1; min-height: 0; display: grid; grid-template-columns: minmax(240px, 300px) minmax(0, 1fr); gap: 20px; align-items: stretch; }
.profile-card { padding: 30px 20px; text-align: center; display: flex; flex-direction: column; align-items: center; justify-content: center; }
.avatar { background: linear-gradient(135deg, #1677ff, #38bdf8); color: #fff; font-size: 26px; font-weight: 800; }
.profile-card h3 { margin: 14px 0 8px; }
.meta { margin-top: 14px; color: var(--muted); font-size: 12px; }
.info-card { padding: 24px; min-height: 0; overflow-y: auto; }
.card-title { font-weight: 700; margin-bottom: 18px; }
@media (max-width: 800px) { .profile-grid { flex: none; grid-template-columns: 1fr; } }
</style>
