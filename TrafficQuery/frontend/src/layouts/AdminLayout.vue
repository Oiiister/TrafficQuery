<template>
  <div class="admin-layout">
    <aside class="sidebar" :class="{ collapsed }">
      <div class="side-brand">
        <div class="side-logo">M</div>
        <div v-show="!collapsed" class="brand-text">
          <div class="side-title">TrafficQuery</div>
          <div class="side-sub">管理后台</div>
        </div>
      </div>

      <el-menu
        :default-active="$route.path"
        :collapse="collapsed"
        :collapse-transition="false"
        router
        background-color="#0f172a"
        text-color="#94a3b8"
        active-text-color="#ffffff"
        class="side-menu"
      >
        <el-menu-item index="/admin/dashboard">
          <el-icon><DataLine /></el-icon><template #title>数据概览</template>
        </el-menu-item>
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon><template #title>用户管理</template>
        </el-menu-item>
        <el-menu-item index="/admin/lines">
          <el-icon><Guide /></el-icon><template #title>线路管理</template>
        </el-menu-item>
        <el-menu-item index="/admin/stations">
          <el-icon><Location /></el-icon><template #title>站点管理</template>
        </el-menu-item>
        <el-menu-item index="/admin/transfers">
          <el-icon><Switch /></el-icon><template #title>换乘管理</template>
        </el-menu-item>
      </el-menu>

      <div class="collapse-row" :title="collapsed ? '展开侧栏' : '收起侧栏'" @click="toggle">
        <el-icon class="collapse-btn">
          <Expand v-if="collapsed" />
          <Fold v-else />
        </el-icon>
        <span v-show="!collapsed" class="collapse-text">{{ collapsed ? '展开侧栏' : '收起侧栏' }}</span>
      </div>

      <el-dropdown trigger="click" placement="top-start" class="side-user-dropdown" @command="onCommand">
        <div class="side-user" :class="{ compact: collapsed }">
          <el-avatar :size="30" class="avatar">{{ initial }}</el-avatar>
          <div v-show="!collapsed" class="side-user-info">
            <div class="side-user-name">{{ auth.user?.username || '管理员' }}</div>
            <div class="side-user-role">管理员</div>
          </div>
          <el-icon v-show="!collapsed" class="side-user-arrow"><ArrowUp /></el-icon>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="front">
              <el-icon><Back /></el-icon>返回前台
            </el-dropdown-item>
            <el-dropdown-item command="logout" divided>
              <el-icon><SwitchButton /></el-icon>退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </aside>

    <section class="admin-main">
      <header class="admin-header">
        <div>
          <div class="admin-title">{{ pageTitle }}</div>
          <div class="admin-sub">城市地铁查询系统 · 管理后台</div>
        </div>
      </header>

      <div class="admin-content">
        <router-view />
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()

const STORAGE_KEY = 'admin-sidebar-collapsed'
const collapsed = ref(localStorage.getItem(STORAGE_KEY) === '1')

watch(collapsed, (value) => localStorage.setItem(STORAGE_KEY, value ? '1' : '0'))

const pageTitle = computed(() => route.meta.title || '管理后台')
const initial = computed(() => (auth.user?.username || 'A').slice(0, 1).toUpperCase())

function toggle() {
  collapsed.value = !collapsed.value
}

function onCommand(command) {
  if (command === 'front') router.push('/')
  if (command === 'logout') {
    auth.logout()
    router.push('/login')
  }
}
</script>

<style scoped>
.admin-layout { height: 100vh; display: flex; background: #f3f6fb; overflow: hidden; }
.sidebar {
  width: 220px;
  flex-shrink: 0;
  background: #0f172a;
  color: #cbd5e1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  min-height: 0;
  position: sticky;
  top: 0;
  transition: width 0.2s ease;
}
.sidebar.collapsed { width: 64px; }
.side-brand { display: flex; align-items: center; gap: 10px; padding: 18px 14px 14px; }
.brand-text { flex: 1; min-width: 0; }
.side-logo {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  background: linear-gradient(135deg, #1677ff, #38bdf8);
  display: grid;
  place-items: center;
  color: #fff;
  font-weight: 800;
  flex-shrink: 0;
}
.side-title { color: #fff; font-weight: 700; font-size: 14px; white-space: nowrap; }
.side-sub { color: #64748b; font-size: 10px; letter-spacing: 0.08em; white-space: nowrap; }
.collapse-btn { color: #64748b; cursor: pointer; font-size: 16px; flex-shrink: 0; }
.collapse-btn:hover { color: #fff; }
.collapse-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 11px 18px;
  border-top: 1px solid #1e293b;
  color: #64748b;
  font-size: 12px;
  cursor: pointer;
  white-space: nowrap;
}
.collapse-row:hover { background: #16213a; color: #fff; }
.sidebar.collapsed .collapse-row { justify-content: center; padding: 11px 0; }

.sidebar.collapsed .side-brand { justify-content: center; padding: 18px 0 14px; gap: 6px; }
.side-menu { border-right: none; flex: 1; min-height: 0; overflow-x: hidden; overflow-y: auto; }
.side-menu:not(.el-menu--collapse) { width: 220px; }
.side-user-dropdown { display: block; width: 100%; }
.side-user {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 16px;
  border-top: none;
  cursor: pointer;
  color: #cbd5e1;
}
.side-user:hover { background: #16213a; color: #fff; }
.side-user.compact { justify-content: center; padding: 14px 0; }
.side-user-info { flex: 1; min-width: 0; }
.side-user-name {
  font-size: 13px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.side-user-role { font-size: 11px; color: #64748b; }
.side-user-arrow { font-size: 12px; color: #64748b; }
.avatar { background: linear-gradient(135deg, #1677ff, #38bdf8); color: #fff; font-weight: 700; flex-shrink: 0; }
.admin-main { flex: 1; min-width: 0; min-height: 0; height: 100vh; display: flex; flex-direction: column; }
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
.admin-content { padding: 20px 24px; min-height: 0; flex: 1; overflow-y: auto; display: flex; flex-direction: column; }
</style>
