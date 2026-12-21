<template>
  <div class="user-layout">
    <header class="topbar">
      <div class="brand" @click="router.push('/')">
        <div class="brand-mark">M</div>
        <div>
          <div class="brand-title">城市地铁</div>
          <div class="brand-sub">TrafficQuery</div>
        </div>
      </div>

      <nav class="nav">
        <router-link to="/" class="nav-item">首页</router-link>
        <router-link to="/query" class="nav-item">线路查询</router-link>
        <router-link to="/favorites" class="nav-item">我的收藏</router-link>
        <router-link to="/history" class="nav-item">查询历史</router-link>
        <router-link v-if="auth.isAdmin" to="/admin" class="nav-item admin-link">管理后台</router-link>
      </nav>

      <div class="right">
        <template v-if="auth.isLoggedIn">
          <el-dropdown trigger="click" @command="onCommand">
            <span class="user-chip">
              <el-avatar :size="30" class="avatar">{{ initial }}</el-avatar>
              <span class="username">{{ auth.user?.username || '用户' }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item v-if="auth.isAdmin" command="admin">管理后台</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button text @click="router.push('/login')">登录</el-button>
          <el-button type="primary" @click="router.push('/register')">注册</el-button>
        </template>
      </div>
    </header>

    <main class="user-main">
      <router-view />
    </main>

    <footer class="footer">
      城市地铁查询系统
    </footer>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const auth = useAuthStore()

const initial = computed(() => (auth.user?.username || 'U').slice(0, 1).toUpperCase())

function onCommand(command) {
  if (command === 'profile') router.push('/profile')
  if (command === 'admin') router.push('/admin')
  if (command === 'logout') {
    auth.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.user-layout { min-height: 100%; display: flex; flex-direction: column; }
.topbar {
  position: sticky;
  top: 0;
  z-index: 20;
  height: 64px;
  padding: 0 32px;
  display: flex;
  align-items: center;
  gap: 32px;
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--border);
}
.brand { display: flex; align-items: center; gap: 10px; cursor: pointer; }
.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  background: linear-gradient(135deg, #1677ff, #38bdf8);
  color: #fff;
  display: grid;
  place-items: center;
  font-weight: 800;
}
.brand-title { font-weight: 700; font-size: 15px; line-height: 1.1; }
.brand-sub { font-size: 10px; color: var(--muted); letter-spacing: 0.08em; }
.nav { display: flex; gap: 6px; flex: 1; }
.nav-item {
  padding: 8px 14px;
  border-radius: 9px;
  color: #4b5563;
  font-size: 14px;
  transition: 0.2s;
}
.nav-item:hover { background: #eef4ff; color: var(--primary); }
.nav-item.router-link-active { background: #e8f1ff; color: var(--primary); font-weight: 600; }
.admin-link { color: #7c3aed; }
.right { display: flex; align-items: center; gap: 8px; }
.user-chip { display: flex; align-items: center; gap: 8px; cursor: pointer; color: #374151; }
.avatar { background: linear-gradient(135deg, #1677ff, #38bdf8); color: #fff; font-weight: 700; }
.username { font-size: 14px; }
.user-main { flex: 1; width: 100%; max-width: 1180px; margin: 0 auto; padding: 26px 24px 40px; }
.footer { text-align: center; padding: 18px; color: #9ca3af; font-size: 12px; }
@media (max-width: 860px) {
  .topbar { padding: 0 16px; gap: 14px; }
  .nav { overflow-x: auto; }
  .username { display: none; }
}
</style>
