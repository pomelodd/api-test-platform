<template>
  <div>
    <div style="display:flex; gap:8px; margin-bottom:16px">
      <el-button type="primary" @click="showCreate = true">
        <el-icon><VideoPlay /></el-icon> New Run
      </el-button>
      <el-button @click="loadRuns"><el-icon><Refresh /></el-icon> Refresh</el-button>
    </div>

    <el-card>
      <el-table :data="runs" stripe border size="small" v-loading="loading">
        <el-table-column prop="name" label="Name" min-width="150" />
        <el-table-column prop="base_url" label="Base URL" min-width="180" show-overflow-tooltip />
        <el-table-column label="Status" width="100">
          <template #default="{ row }">
            <el-tag :type="runStatusType(row.status)">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Results" width="200">
          <template #default="{ row }">
            <span style="color:#67c23a">{{ row.passed }}P</span>
            /
            <span style="color:#f56c6c">{{ row.failed }}F</span>
            /
            <span style="color:#e6a23c">{{ row.errored }}E</span>
            / {{ row.total }}T
          </template>
        </el-table-column>
        <el-table-column label="Pass Rate" width="100">
          <template #default="{ row }">
            {{ row.total ? Math.round(row.passed / row.total * 100) + '%' : '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="Created" width="160" />
        <el-table-column label="Actions" width="130" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewRun(row.id)">Details</el-button>
            <el-popconfirm title="Delete this run?" @confirm="deleteRun(row.id)">
              <template #reference>
                <el-button size="small" type="danger">Del</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Create Run Dialog -->
    <el-dialog v-model="showCreate" title="New Test Run" width="500px">
      <el-form :model="createForm" label-width="130px" size="small">
        <el-form-item label="Run Name">
          <el-input v-model="createForm.name" placeholder="e.g. Sprint 12 Regression" />
        </el-form-item>
        <el-form-item label="Base URL">
          <el-input v-model="createForm.base_url" placeholder="https://api.example.com" />
        </el-form-item>
        <el-form-item label="Global Headers">
          <el-input v-model="createForm.headersText" type="textarea" :rows="4"
            placeholder='{"Authorization": "Bearer token"}' />
        </el-form-item>
        <el-form-item label="LLM Evaluation">
          <el-switch v-model="createForm.use_llm_evaluation" />
          <span style="margin-left:8px; color:#999; font-size:12px">Uses more tokens</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">Cancel</el-button>
        <el-button type="primary" @click="createRun" :loading="creating">Start Run</el-button>
      </template>
    </el-dialog>

    <!-- Results Drawer -->
    <el-drawer v-model="drawerVisible" title="Run Results" size="70%">
      <template v-if="runDetail">
        <el-descriptions :column="4" border style="margin-bottom:16px">
          <el-descriptions-item label="Name">{{ runDetail.name }}</el-descriptions-item>
          <el-descriptions-item label="Status">
            <el-tag :type="runStatusType(runDetail.status)">{{ runDetail.status }}</el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="Total">{{ runDetail.total }}</el-descriptions-item>
          <el-descriptions-item label="Passed"><span style="color:#67c23a">{{ runDetail.passed }}</span></el-descriptions-item>
          <el-descriptions-item label="Failed"><span style="color:#f56c6c">{{ runDetail.failed }}</span></el-descriptions-item>
          <el-descriptions-item label="Errored"><span style="color:#e6a23c">{{ runDetail.errored }}</span></el-descriptions-item>
          <el-descriptions-item label="Base URL" :span="2">{{ runDetail.base_url }}</el-descriptions-item>
        </el-descriptions>

        <el-table :data="runDetail.results" stripe border size="small">
          <el-table-column prop="case_name" label="Case" min-width="180" show-overflow-tooltip />
          <el-table-column label="Category" width="130">
            <template #default="{ row }">
              <el-tag :type="categoryType(row.category)" size="small">{{ row.category }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="method" label="Method" width="70" />
          <el-table-column prop="path" label="Path" min-width="140" show-overflow-tooltip />
          <el-table-column label="Status" width="90">
            <template #default="{ row }">
              <el-tag :type="resultType(row.status)">{{ row.status }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="actual_status" label="HTTP" width="70" />
          <el-table-column prop="duration_ms" label="ms" width="70" />
          <el-table-column label="Eval / Error" min-width="160" show-overflow-tooltip>
            <template #default="{ row }">
              <span v-if="row.error_message" style="color:#f56c6c">{{ row.error_message }}</span>
              <span v-else-if="row.evaluation?.reason">{{ row.evaluation.reason }}</span>
            </template>
          </el-table-column>
        </el-table>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { testRunsApi } from '../api/index.js'

const runs = ref([])
const loading = ref(false)
const showCreate = ref(false)
const creating = ref(false)
const drawerVisible = ref(false)
const runDetail = ref(null)

const createForm = ref({
  name: 'Test Run',
  base_url: '',
  headersText: '{}',
  use_llm_evaluation: false,
})

async function loadRuns() {
  loading.value = true
  try {
    runs.value = await testRunsApi.list()
  } finally {
    loading.value = false
  }
}

async function createRun() {
  if (!createForm.value.base_url) {
    ElMessage.error('Base URL is required')
    return
  }
  try {
    const headers = JSON.parse(createForm.value.headersText || '{}')
    creating.value = true
    await testRunsApi.create({
      name: createForm.value.name,
      base_url: createForm.value.base_url,
      headers,
      use_llm_evaluation: createForm.value.use_llm_evaluation,
    })
    ElMessage.success('Run started')
    showCreate.value = false
    loadRuns()
  } catch (e) {
    ElMessage.error(typeof e === 'string' ? e : 'Failed: ' + e)
  } finally {
    creating.value = false
  }
}

async function viewRun(id) {
  runDetail.value = await testRunsApi.get(id)
  drawerVisible.value = true
}

async function deleteRun(id) {
  await testRunsApi.delete(id)
  loadRuns()
}

function runStatusType(s) {
  return { completed: 'success', running: 'warning', failed: 'danger', pending: 'info' }[s] || ''
}
function resultType(s) {
  return { passed: 'success', failed: 'danger', error: 'warning' }[s] || ''
}
function categoryType(c) {
  return { normal: 'success', param_validation: 'warning', boundary: 'info', permission: 'danger', business: '' }[c] || ''
}

onMounted(loadRuns)
</script>
