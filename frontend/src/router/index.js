import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import ApiCaptures from '../views/ApiCaptures.vue'
import ApiSchemas from '../views/ApiSchemas.vue'
import TestCases from '../views/TestCases.vue'
import TestRuns from '../views/TestRuns.vue'
import Settings from '../views/Settings.vue'

const routes = [
  { path: '/', redirect: '/dashboard' },
  { path: '/dashboard', component: Dashboard, meta: { title: 'Dashboard' } },
  { path: '/captures', component: ApiCaptures, meta: { title: 'API Captures' } },
  { path: '/schemas', component: ApiSchemas, meta: { title: 'API Schemas' } },
  { path: '/test-cases', component: TestCases, meta: { title: 'Test Cases' } },
  { path: '/test-runs', component: TestRuns, meta: { title: 'Test Runs' } },
  { path: '/settings', component: Settings, meta: { title: 'Settings' } },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
