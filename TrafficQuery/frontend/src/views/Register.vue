<template>
  <div class="auth-page">
    <div class="deco deco-1"></div>
    <div class="deco deco-2"></div>

    <div class="auth-left">
      <div class="pill">TrafficQuery</div>
      <h1>创建账号</h1>
      <p>注册后可以收藏线路、保存查询历史。</p>
      <ul>
        <li><el-icon><Star /></el-icon> 收藏常用线路</li>
        <li><el-icon><Clock /></el-icon> 查看查询历史</li>
      </ul>
    </div>

    <div class="auth-card card">
      <div class="card-head">
        <h2>注册</h2>
        <p>填写信息创建普通用户账号</p>
      </div>

      <el-form ref="formRef" :model="form" :rules="rules" label-position="top">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username" size="large" placeholder="3~50 个字符" :prefix-icon="User" />
        </el-form-item>
        <el-form-item label="手机号（可选）" prop="phone">
          <el-input v-model="form.phone" size="large" placeholder="用于联系，可不填" :prefix-icon="Phone" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" size="large" type="password" show-password placeholder="至少 6 位" :prefix-icon="Lock" />
        </el-form-item>
        <el-form-item label="确认密码" prop="confirm">
          <el-input v-model="form.confirm" size="large" type="password" show-password placeholder="再次输入密码" :prefix-icon="Lock" />
        </el-form-item>
        <el-button class="submit" type="primary" size="large" :loading="loading" @click="submit">注册</el-button>
      </el-form>

      <div class="card-foot">
        已有账号？<router-link to="/login" class="link">返回登录</router-link>
      </div>
    </div>
  </div>
</template>




<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Lock, Phone, User } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()
const formRef = ref()
const loading = ref(false)
const form = reactive({ username: '', phone: '', password: '', confirm: '' })

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度为 3~50 个字符', trigger: 'blur' },
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 72, message: '密码长度为 6~72 个字符', trigger: 'blur' },
  ],
  confirm: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== form.password) callback(new Error('两次输入的密码不一致'))
        else callback()
      },
      trigger: 'blur',
    },
  ],
}

async function submit() {
  const ok = await formRef.value.validate().catch(() => false)
  if (!ok) return
  loading.value = true
  try {
    await auth.register({ username: form.username, password: form.password, phone: form.phone || null })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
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
.deco { position: absolute; border-radius: 50%; opacity: 0.18; background: #fff; }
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
.auth-card { width: 430px; padding: 34px 36px; position: relative; z-index: 1; }
.card-head h2 { margin: 0 0 6px; font-size: 26px; }
.card-head p { margin: 0 0 20px; color: var(--muted); font-size: 13px; }
.submit { width: 100%; margin-top: 4px; }
.card-foot { margin-top: 16px; text-align: center; color: var(--muted); font-size: 13px; }
.link { color: var(--primary); font-weight: 600; }
@media (max-width: 900px) {
  .auth-page { flex-direction: column; gap: 30px; }
  .auth-left h1 { font-size: 28px; white-space: normal; }
  .auth-card { width: 100%; max-width: 430px; }
}
</style>
