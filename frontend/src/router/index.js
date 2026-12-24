import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '@/layouts/MainLayout.vue'

const routes = [
  { path: '/login', name: 'login', component: () => import('@/views/Login.vue'), meta: { public: true } },
  { path: '/register', name: 'register', component: () => import('@/views/Register.vue'), meta: { public: true } },
  {
    path: '/', component: MainLayout, redirect: '/home',
    children: [
      { path: 'home', name: 'home', component: () => import('@/views/Home.vue'), meta: { title: '首页' } },
      { path: 'labs', name: 'labs', component: () => import('@/views/Labs.vue'), meta: { title: '实验室' } },
      { path: 'bookings', name: 'bookings', component: () => import('@/views/MyBookings.vue'), meta: { title: '我的预约' } },
      { path: 'assistant', name: 'assistant', component: () => import('@/views/Assistant.vue'), meta: { title: 'AI 助手' } },
      { path: 'profile', name: 'profile', component: () => import('@/views/Profile.vue'), meta: { title: '个人中心' } },
      { path: 'admin/users', name: 'admin-users', component: () => import('@/views/admin/Users.vue'), meta: { title: '用户管理', admin: true } },
      { path: 'admin/labs', name: 'admin-labs', component: () => import('@/views/admin/LabsAdmin.vue'), meta: { title: '实验室管理', admin: true } },
      { path: 'admin/equipments', name: 'admin-equipments', component: () => import('@/views/admin/Equipments.vue'), meta: { title: '设备管理', admin: true } },
      { path: 'admin/bookings', name: 'admin-bookings', component: () => import('@/views/admin/Bookings.vue'), meta: { title: '预约审核', admin: true } }
    ]
  }
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('lab_token')
  if (!to.meta.public && !token) return next({ path: '/login', query: { redirect: to.fullPath } })
  if (to.path === '/login' && token) return next('/home')
  let role = 'student'
  try { role = JSON.parse(localStorage.getItem('lab_user') || '{}').role || 'student' } catch { /* ignore */ }
  if (to.meta.admin && role !== 'admin') return next('/home')
  next()
})

export default router
