import { createRouter, createWebHistory } from 'vue-router'

export const showLoginModal = { value: false }
export const loginRedirectTo = { value: '' }

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  scrollBehavior(to, _from, savedPosition) {
    if (to.hash) return { left: 0, top: 0 }
    if (savedPosition) return savedPosition
    return { left: 0, top: 0 }
  },
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/HomeView.vue'),
    },
    {
      path: '/lookup',
      name: 'lookup',
      component: () => import('../views/OrderLookupView.vue'),
    },
    {
      path: '/order-lookup',
      name: 'order-lookup',
      component: () => import('../views/OrderLookupView.vue'),
    },
    {
      path: '/my/orders',
      name: 'my-orders',
      component: () => import('../views/MyOrdersView.vue'),
      meta: { requiresUser: true },
    },
    {
      path: '/my/profile',
      name: 'my-profile',
      component: () => import('../views/MyProfileView.vue'),
      meta: { requiresUser: true },
    },
    {
      path: '/my/monthly-card',
      name: 'my-monthly-card',
      component: () => import('../views/MyMonthlyCardView.vue'),
      meta: { requiresUser: true },
    },
    {
      path: '/my/benefits',
      name: 'my-benefits',
      component: () => import('../views/MyBenefitsView.vue'),
      meta: { requiresUser: true },
    },
    {
      path: '/payment/success',
      name: 'payment-success',
      component: () => import('../views/PaymentSuccessView.vue'),
    },
    {
      path: '/payment/cancel',
      name: 'payment-cancel',
      component: () => import('../views/PaymentCancelView.vue'),
    },
    {
      path: '/driver/login',
      name: 'driver-login',
      component: () => import('../views/DriverLoginView.vue'),
    },
    {
      path: '/driver/tasks',
      name: 'driver-tasks',
      component: () => import('../views/DriverTasksView.vue'),
    },
    {
      path: '/admin/login',
      name: 'admin-login',
      component: () => import('../views/admin/LoginView.vue'),
    },
    {
      path: '/admin',
      component: () => import('../views/admin/AdminLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        { path: '', redirect: '/admin/dashboard' },
        { path: 'dashboard', name: 'admin-dashboard', component: () => import('../views/admin/DashboardView.vue') },
        { path: 'schedule', name: 'admin-schedule', component: () => import('../views/admin/ScheduleView.vue') },
        { path: 'orders', name: 'admin-orders', component: () => import('../views/admin/OrdersView.vue') },
        { path: 'menus', name: 'admin-menus', component: () => import('../views/admin/MenusView.vue') },
        { path: 'dish-library', name: 'admin-dish-library', component: () => import('../views/admin/DishLibraryView.vue') },
        { path: 'plans', name: 'admin-plans', component: () => import('../views/admin/PlansView.vue') },
        { path: 'cycles', name: 'admin-cycles', component: () => import('../views/admin/CyclesView.vue') },
        { path: 'redeem', name: 'admin-redeem', component: () => import('../views/admin/RedeemView.vue') },
        { path: 'prep', name: 'admin-prep', component: () => import('../views/admin/PrepView.vue') },
        { path: 'delivery', name: 'admin-delivery', component: () => import('../views/admin/DeliveryView.vue') },
        {
          path: 'drivers',
          name: 'admin-drivers',
          component: () => import('../views/admin/DriversView.vue'),
        },
        { path: 'users', name: 'admin-users', component: () => import('../views/admin/UsersView.vue') },
        { path: 'finance', name: 'admin-finance', component: () => import('../views/admin/FinanceView.vue') },
        { path: 'areas', name: 'admin-areas', component: () => import('../views/admin/AreasView.vue') },
        { path: 'content', name: 'admin-content', component: () => import('../views/admin/ContentView.vue') },
        { path: 'sms-config', name: 'admin-sms-config', component: () => import('../views/admin/SmsConfigView.vue') },
      ],
    },
  ],
})

router.beforeEach((to) => {
  if (to.matched.some(r => r.meta.requiresAuth)) {
    const token = localStorage.getItem('admin_token')
    if (!token) {
      return { name: 'admin-login' }
    }
  }
  if (to.matched.some(r => r.meta.requiresUser)) {
    const token = localStorage.getItem('user_token')
    if (!token) {
      loginRedirectTo.value = to.fullPath
      showLoginModal.value = true
      return { name: 'home' }
    }
  }
})

export default router
