<template>
  <div class="user-layout">
    <aside class="sidebar" :class="{ collapsed }">
      <div class="side-brand">
        <div class="side-logo">M</div>
        <div v-show="!collapsed" class="brand-text">
          <div class="side-title">城市地铁</div>
          <div class="side-sub">TrafficQuery</div>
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
        <el-menu-item index="/">
          <el-icon><House /></el-icon><template #title>首页</template>
        </el-menu-item>
        <el-menu-item index="/query">
          <el-icon><Search /></el-icon><template #title>线路查询</template>
        </el-menu-item>
        <el-menu-item index="/favorites">
          <el-icon><Star /></el-icon><template #title>我的收藏</template>
        </el-menu-item>
        <el-menu-item index="/history">
          <el-icon><Clock /></el-icon><template #title>查询历史</template>
        </el-menu-item>
        <el-menu-item index="/profile">
          <el-icon><User /></el-icon><template #title>个人中心</template>
        </el-menu-item>
        <el-menu-item-group v-if="auth.isAdmin" title="管理后台">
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
        </el-menu-item-group>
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
            <div class="side-user-name">{{ auth.user?.username || '用户' }}</div>
            <div class="side-user-role">{{ auth.isAdmin ? '管理员' : '普通用户' }}</div>
          </div>
          <el-icon v-show="!collapsed" class="side-user-arrow"><ArrowUp /></el-icon>
        </div>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="profile">
              <el-icon><User /></el-icon>个人中心
            </el-dropdown-item>
            <el-dropdown-item v-if="auth.isAdmin" command="admin">
              <el-icon><DataLine /></el-icon>管理后台
            </el-dropdown-item>
            <el-dropdown-item command="logout" divided>
              <el-icon><SwitchButton /></el-icon>退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </aside>

    <section class="user-main">
      <header class="user-header">
        <div>
          <div class="user-title">{{ pageTitle }}</div>
          <div class="user-sub">{{ pageSub }}</div>
        </div>
      </header>

      <div class="user-content">
        <!-- 只缓存线路查询页：切走再切回来时，查询条件 / 方案 / 地图缩放都还在 -->
        <router-view v-slot="{ Component }">
          <keep-alive include="QueryPage">
            <component :is="Component" />
          </keep-alive>
        </router-view>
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

const STORAGE_KEY = 'sidebar-collapsed'
const collapsed = ref(localStorage.getItem(STORAGE_KEY) === '1')

watch(collapsed, (value) => localStorage.setItem(STORAGE_KEY, value ? '1' : '0'))

const pageTitle = computed(() => route.meta.title || '首页')
const pageSub = computed(() =>
  route.path.startsWith('/admin') ? '城市地铁查询系统 · 管理后台' : '城市地铁查询系统',
)
const initial = computed(() => (auth.user?.username || 'U').slice(0, 1).toUpperCase())

function toggle() {
  collapsed.value = !collapsed.value
}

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
.user-layout { height: 100vh; display: flex; background: var(--bg); overflow: hidden; }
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
  cursor: pointer;
}
.side-title { color: #fff; font-weight: 700; font-size: 14px; white-space: nowrap; }
.side-sub { color: #64748b; font-size: 10px; letter-spacing: 0.08em; white-space: nowrap; }
.collapse-btn {
  color: #64748b;
  cursor: pointer;
  font-size: 16px;
  flex-shrink: 0;
}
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
.side-menu :deep(.el-menu-item-group__title) {
  padding: 14px 18px 6px;
  color: #64748b;
  font-size: 11px;
  letter-spacing: 0.08em;
}
.sidebar.collapsed .side-menu :deep(.el-menu-item-group__title) { display: none; }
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
.user-main { flex: 1; min-width: 0; min-height: 0; height: 100vh; display: flex; flex-direction: column; }
.user-header {
  height: 68px;
  padding: 0 26px;
  background: #fff;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
}
.user-title { font-size: 18px; font-weight: 700; }
.user-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }
.user-content { padding: 20px 24px; width: 100%; min-height: 0; flex: 1; overflow-y: auto; display: flex; flex-direction: column; }
@media (max-width: 860px) {
  .sidebar { width: 64px; }
  .user-content { padding: 18px 14px 30px; }
}
</style>
