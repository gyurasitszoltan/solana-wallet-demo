import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'dashboard',
    component: () => import('../views/DashboardView.vue'),
  },
  {
    path: '/wallet',
    name: 'wallet',
    component: () => import('../views/WalletView.vue'),
  },
  {
    path: '/wallet/:address',
    name: 'wallet-detail',
    component: () => import('../views/WalletView.vue'),
  },
  {
    path: '/transactions',
    name: 'transactions',
    component: () => import('../views/TransactionsView.vue'),
  },
  {
    path: '/new-tokens',
    name: 'new-tokens',
    component: () => import('../views/NewTokensView.vue'),
  },
  {
    path: '/defi',
    name: 'defi',
    component: () => import('../views/DefiView.vue'),
  },
  {
    path: '/network',
    name: 'network',
    component: () => import('../views/NetworkView.vue'),
  },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
