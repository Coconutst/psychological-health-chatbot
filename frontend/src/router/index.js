import { createRouter, createWebHistory } from 'vue-router'

// 懒加载组件
const ChatView = () => import('../views/ChatView.vue')
const LoginView = () => import('../views/LoginView.vue')
const ProfileView = () => import('../views/ProfileView.vue')
const NotFound = () => import('../views/NotFound.vue')

const routes = [
  {
    path: '/',
    name: 'Home',
    component: ChatView,
    meta: { requiresAuth: false }
  },
  {
    path: '/chat/:id?',
    name: 'Chat',
    component: ChatView,
    meta: { requiresAuth: false }
  },
  {
    path: '/login',
    name: 'Login',
    component: LoginView,
    meta: { guestOnly: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: ProfileView,
    meta: { requiresAuth: true }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: NotFound
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 简单的路由守卫
router.beforeEach((to, from, next) => {
  // 这里可以添加更复杂的鉴权逻辑，暂时简单放行或根据 meta 检查 token
  // 由于状态管理在 Pinia 中，这里需要等到 Pinia 设置好后再完善
  next()
})

export default router
