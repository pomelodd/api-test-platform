<template>
  <div>
    <el-row :gutter="16" style="margin-bottom:24px">
      <el-col :span="6" v-for="card in statCards" :key="card.label">
        <el-card shadow="hover">
          <div style="display:flex; align-items:center; gap:12px">
            <el-icon :size="36" :color="card.color"><component :is="card.icon" /></el-icon>
            <div>
              <div style="font-size:28px; font-weight:bold">{{ card.value }}</div>
              <div style="color:#999; font-size:13px">{{ card.label }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-card header="Last Test Run" v-if="stats.last_run">
      <el-descriptions :column="4" border>
        <el-descriptions-item label="Name">{{ stats.last_run.name }}</el-descriptions-item>
        <el-descriptions-item label="Status">
          <el-tag :type="runStatusType(stats.last_run.status)">{{ stats.last_run.status }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="Total">{{ stats.last_run.total }}</el-descriptions-item>
        <el-descriptions-item label="Passed">
          <span style="color:#67c23a">{{ stats.last_run.passed }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="Failed">
          <span style="color:#f56c6c">{{ stats.last_run.failed }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="Errored">
          <span style="color:#e6a23c">{{ stats.last_run.errored }}</span>
        </el-descriptions-item>
        <el-descriptions-item label="Base URL">{{ stats.last_run.base_url }}</el-descriptions-item>
        <el-descriptions-item label="Created">{{ stats.last_run.created_at }}</el-descriptions-item>
      </el-descriptions>
    </el-card>
    <el-empty v-else description="No test runs yet" />
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { dashboardApi } from '../api/index.js'

const stats = ref({ captures: 0, schemas: 0, test_cases: 0, runs: 0, last_run: null })

const statCards = computed(() => [
  { label: 'API Captures', value: stats.value.captures, icon: 'Collection', color: '#409eff' },
  { label: 'API Schemas', value: stats.value.schemas, icon: 'Document', color: '#67c23a' },
  { label: 'Test Cases', value: stats.value.test_cases, icon: 'List', color: '#e6a23c' },
  { label: 'Test Runs', value: stats.value.runs, icon: 'VideoPlay', color: '#f56c6c' },
])

function runStatusType(s) {
  return { completed: 'success', running: 'warning', failed: 'danger', pending: 'info' }[s] || ''
}

onMounted(async () => {
  stats.value = await dashboardApi.stats()
})
</script>
