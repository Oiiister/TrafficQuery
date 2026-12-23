import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/Login.vue'),
    meta: { guestOnly: true },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('../views/Register.vue'),
    meta: { guestOnly: true },
  },
  {
    path: '/',
    component: () => import('../layouts/UserLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', name: 'home', component: () => import('../views/Home.vue'), meta: { title: '首页' } },
      { path: 'query', name: 'query', component: () => import('../views/Query.vue'), meta: { title: '线路查询' } },
      { path: 'lines/:id', name: 'line-detail', component: () => import('../views/LineDetail.vue'), meta: { title: '线路详情' } },
      { path: 'favorites', name: 'favorites', component: () => import('../views/Favorites.vue'), meta: { requiresAuth: true, title: '我的收藏' } },
      { path: 'history', name: 'history', component: () => import('../views/History.vue'), meta: { requiresAuth: true, title: '查询历史' } },
      { path: 'profile', name: 'profile', component: () => import('../views/Profile.vue'), meta: { requiresAuth: true, title: '个人中心' } },
      { path: 'admin', redirect: '/admin/dashboard', meta: { requiresAdmin: true } },
      { path: 'admin/dashboard', name: 'admin-dashboard', component: () => import('../views/admin/Dashboard.vue'), meta: { requiresAdmin: true, title: '数据概览' } },
      { path: 'admin/users', name: 'admin-users', component: () => import('../views/admin/Users.vue'), meta: { requiresAdmin: true, title: '用户管理' } },
      { path: 'admin/lines', name: 'admin-lines', component: () => import('../views/admin/Lines.vue'), meta: { requiresAdmin: true, title: '线路管理' } },
      { path: 'admin/stations', name: 'admin-stations', component: () => import('../views/admin/Stations.vue'), meta: { requiresAdmin: true, title: '站点管理' } },
      { path: 'admin/transfers', name: 'admin-transfers', component: () => import('../views/admin/Transfers.vue'), meta: { requiresAdmin: true, title: '换乘管理' } },
    ],
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach(async (to) => {
  const auth = useAuthStore()

  if (to.meta.guestOnly && auth.token) return { name: 'home' }

  if (to.meta.requiresAuth && !auth.token) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }

  if (auth.token && !auth.user) {
    try {
      await auth.fetchMe()
    } catch {
      auth.logout()
      if (to.meta.requiresAuth || to.meta.requiresAdmin) {
        return { name: 'login', query: { redirect: to.fullPath } }
      }
    }
  }

  if (to.meta.requiresAdmin && !auth.isAdmin) return { name: 'home' }

  return true
})

export default router
