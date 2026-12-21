<template>
  <div>
    <div class="page-head">
      <div>
        <h2>个人中心</h2>
        <p>账号信息与安全设置</p>
      </div>
    </div>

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
            <el-button type="primary" plain @click="todo">修改密码</el-button>
          </el-form-item>
        </el-form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const user = computed(() => auth.user)
const initial = computed(() => (user.value?.username || 'U').slice(0, 1).toUpperCase())

function formatTime(value) {
  if (!value) return '-'
  return String(value).replace('T', ' ').slice(0, 19)
}

function todo() {
  ElMessage.info('修改密码接口待接入')
}
</script>

<style scoped>
.profile-grid { display: grid; grid-template-columns: 280px 1fr; gap: 20px; align-items: start; }
.profile-card { padding: 30px 20px; text-align: center; }
.avatar { background: linear-gradient(135deg, #1677ff, #38bdf8); color: #fff; font-size: 26px; font-weight: 800; }
.profile-card h3 { margin: 14px 0 8px; }
.meta { margin-top: 14px; color: var(--muted); font-size: 12px; }
.info-card { padding: 24px; }
.card-title { font-weight: 700; margin-bottom: 18px; }
@media (max-width: 800px) { .profile-grid { grid-template-columns: 1fr; } }
</style>
