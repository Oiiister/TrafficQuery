<template>
  <div class="auth-page">
    <div class="deco deco-1"></div>
    <div class="deco deco-2"></div>

    <div class="auth-left">
      <div class="pill">TrafficQuery</div>
      <h1>城市地铁出行查询系统</h1>
      <ul>
        <li><el-icon><Guide /></el-icon> 线路与站序管理</li>
        <li><el-icon><Switch /></el-icon> 同站 / 出站换乘</li>
        <li><el-icon><DataLine /></el-icon> 查询数据统计</li>
      </ul>
    </div>

    <div class="auth-card card">
      <div class="card-head">
        <h2>登录</h2>
        <p>欢迎回来，请登录后继续</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" label-position="top" @keyup.enter="submit">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" size="large" placeholder="请输入用户名" :prefix-icon="User" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" size="large" type="password" show-password placeholder="请输入密码" :prefix-icon="Lock" />
        </el-form-item>
        <el-button class="submit" type="primary" size="large" :loading="loading" @click="submit">登录</el-button>
      </el-form>

      <div class="card-foot">
        还没有账号？<router-link to="/register" class="link">立即注册</router-link>
      </div>
      
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Lock, User } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()

const isDev = import.meta.env.DEV
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', password: '' })

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

async function submit() {
  const ok = await formRef.value.validate().catch(() => false)
  if (!ok) return
  loading.value = true
  try {
    await auth.login({ ...form })
    ElMessage.success('登录成功')
    router.push(route.query.redirect || '/')
  } catch {
    // 错误提示由 axios 拦截器统一处理
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 80px;
  padding: 40px;
  background: radial-gradient(circle at 20% 20%, #e8f1ff 0, transparent 45%),
    linear-gradient(135deg, #0f172a 0%, #173a6b 55%, #1677ff 100%);
  position: relative;
  overflow: hidden;
}
.deco { position: absolute; border-radius: 50%; filter: blur(2px); opacity: 0.18; background: #fff; }
.deco-1 { width: 420px; height: 420px; top: -120px; right: 12%; }
.deco-2 { width: 260px; height: 260px; bottom: -80px; left: 8%; }
.auth-left { color: #fff; max-width: 560px; position: relative; z-index: 1; }
.pill {
  display: inline-block;
  padding: 5px 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 12px;
  letter-spacing: 0.12em;
  margin-bottom: 20px;
}
.auth-left h1 { font-size: 42px; line-height: 1.2; margin: 0 0 18px; white-space: nowrap; letter-spacing: -0.5px; }
.auth-left p { color: rgba(255, 255, 255, 0.78); line-height: 1.8; margin: 0 0 26px; }
.auth-left ul { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 12px; }
.auth-left li { display: flex; align-items: center; gap: 10px; color: rgba(255, 255, 255, 0.9); }
.auth-card { width: 400px; padding: 36px; position: relative; z-index: 1; }
.card-head h2 { margin: 0 0 6px; font-size: 26px; }
.card-head p { margin: 0 0 24px; color: var(--muted); font-size: 13px; }
.submit { width: 100%; margin-top: 4px; }
.card-foot { margin-top: 18px; text-align: center; color: var(--muted); font-size: 13px; }
.link { color: var(--primary); font-weight: 600; }
.demo-tip {
  margin-top: 16px;
  padding: 9px 12px;
  border-radius: 9px;
  background: #f1f5ff;
  color: #4b5563;
  font-size: 12px;
  text-align: center;
}
@media (max-width: 900px) {
  .auth-page { flex-direction: column; gap: 30px; }
  .auth-left h1 { font-size: 28px; white-space: normal; }
  .auth-card { width: 100%; max-width: 420px; }
}
</style>
