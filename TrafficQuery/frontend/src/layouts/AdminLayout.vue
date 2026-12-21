<template>
  <div class="admin-layout">
    <aside class="sidebar">
      <div class="side-brand">
        <div class="side-logo">M</div>
        <div>
          <div class="side-title">TrafficQuery</div>
          <div class="side-sub">管理后台</div>
        </div>
      </div>

      <el-menu
        :default-active="$route.path"
        router
        background-color="#0f172a"
        text-color="#94a3b8"
        active-text-color="#ffffff"
        class="side-menu"
      >
        <el-menu-item index="/admin/dashboard">
          <el-icon><DataLine /></el-icon><span>数据概览</span>
        </el-menu-item>
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon><span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/lines">
          <el-icon><Guide /></el-icon><span>线路管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/stations">
          <el-icon><Location /></el-icon><span>站点管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/transfers">
          <el-icon><Switch /></el-icon><span>换乘管理</span>
        </el-menu-item>
      </el-menu>

      <div class="side-footer" @click="router.push('/')">
        <el-icon><Back /></el-icon><span>返回前台</span>
      </div>
    </aside>

    <section class="admin-main">
      <header class="admin-header">
        <div>
          <div class="admin-title">{{ pageTitle }}</div>
          <div class="admin-sub">城市地铁查询系统 · 管理后台</div>
        </div>
        <el-dropdown trigger="click" @command="onCommand">
          <span class="admin-user">
            <el-avatar :size="30" class="avatar">{{ initial }}</el-avatar>
            <span>{{ auth.user?.username || '管理员' }}</span>
            <el-icon><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="front">返回前台</el-dropdown-item>
              <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </header>

      <div class="admin-content">
        <router-view />
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const pageTitle = computed(() => route.meta.title || '管理后台')
const initial = computed(() => (auth.user?.username || 'A').slice(0, 1).toUpperCase())

function onCommand(command) {
  if (command === 'front') router.push('/')
  if (command === 'logout') {
    auth.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.admin-layout { min-height: 100%; display: flex; background: #f3f6fb; }
.sidebar {
  width: 220px;
  flex-shrink: 0;
  background: #0f172a;
  color: #cbd5e1;
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}
.side-brand { display: flex; align-items: center; gap: 10px; padding: 20px 18px 16px; }
.side-logo {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  background: linear-gradient(135deg, #1677ff, #38bdf8);
  display: grid;
  place-items: center;
  color: #fff;
  font-weight: 800;
}
.side-title { color: #fff; font-weight: 700; font-size: 14px; }
.side-sub { color: #64748b; font-size: 10px; letter-spacing: 0.08em; }
.side-menu { border-right: none; flex: 1; }
.side-footer {
  padding: 16px 18px;
  display: flex;
  align-items: center;
  gap: 8px;
  color: #94a3b8;
  cursor: pointer;
  border-top: 1px solid #1e293b;
  font-size: 13px;
}
.side-footer:hover { color: #fff; }
.admin-main { flex: 1; min-width: 0; }
.admin-header {
  height: 68px;
  padding: 0 26px;
  background: #fff;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.admin-title { font-size: 18px; font-weight: 700; }
.admin-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
.admin-user { display: flex; align-items: center; gap: 8px; cursor: pointer; color: #374151; font-size: 13px; }
.avatar { background: linear-gradient(135deg, #1677ff, #38bdf8); color: #fff; font-weight: 700; }
.admin-content { padding: 24px 26px 40px; }
</style>
