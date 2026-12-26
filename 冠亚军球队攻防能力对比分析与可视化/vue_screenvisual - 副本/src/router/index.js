import {createRouter, createWebHistory} from 'vue-router'
import Login from '@/views/LoginView.vue'
import Register from '@/views/RegisterView.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: {noLayout: true}
  },
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: {noLayout: true}
  },
  {
    path: '/v/main',
    name: 'main',
    component: () => import('@/views/MainView.vue'),
  },
  {
    path: '/v/file',
    name: 'profile',
    component: () => import('@/views/FileView.vue'),
  },
  {
    path: '/v/cloud',
    name:'cloud',
    component: () => import('@/views/Bar1View.vue'),
  },
  {
    path: '/v/pie',
    name:'pie',
    component: () => import('@/views/SplatView.vue'),
  },
   {
    path: '/v/box',
    name:'box',
    component: () => import('@/views/RadarView.vue'),
  },
  {
    path: '/v/hotmap',
    name:'hotmap',
    component: () => import('@/views/HeatmapView.vue'),
  },

  {
    path: '/v/chat',
    name: 'chat',
    component: () => import('@/views/ChatView.vue'),
  },

]
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: routes
})

// 路由守卫
// 确保路由守卫逻辑正确
router.beforeEach((to, from, next) => {
  const isAuthenticated = localStorage.getItem('userKey');
  console.log("认证状态:", isAuthenticated); // 应显示 access token
  if (!isAuthenticated && to.path.startsWith('/v')) {
    next('/login');
  } else {
    next();
  }
});
export default router
