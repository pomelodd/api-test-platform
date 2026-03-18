<template>
  <div>
    <div style="display:flex; gap:8px; margin-bottom:16px">
      <el-button type="primary" @click="analyzeAll" :loading="analyzingAll">
        <el-icon><MagicStick /></el-icon> Analyze All
      </el-button>
      <el-button @click="loadSchemas">
        <el-icon><Refresh /></el-icon> Refresh
      </el-button>
    </div>

    <el-card>
      <el-table :data="schemas" stripe border size="small" v-loading="loading">
        <el-table-column label="Method" width="80">
          <template #default="{ row }">
            <el-tag :type="methodType(row.method)" size="small">{{ row.method }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="path" label="Path" min-width="200" show-overflow-tooltip />
        <el-table-column prop="host" label="Host" width="180" show-overflow-tooltip />
        <el-table-column prop="sample_count" label="Samples" width="80" />
        <el-table-column label="Status" width="140">
          <template #default="{ row }">
            <el-tag :type="statusType(row.status)" size="small">{{ row.status }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Purpose" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            {{ row.analysis?.api_purpose || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="updated_at" label="Updated" width="160" />
        <el-table-column label="Actions" width="220" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="analyze(row)" :loading="row._analyzing">Analyze</el-button>
            <el-button size="small" type="success" @click="generateCases(row)" :loading="row._generating">
              Gen Cases
            </el-button>
            <el-button size="small" type="info" @click="viewSchema(row)">View</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Schema detail drawer -->
    <el-drawer v-model="drawerVisible" :title="selectedSchema?.method + ' ' + selectedSchema?.path" size="50%">
      <template v-if="selectedSchema">
        <el-descriptions title="Analysis" :column="1" border style="margin-bottom:16px">
          <el-descriptions-item v-for="(v, k) in selectedSchema.analysis" :key="k" :label="k">
            {{ Array.isArray(v) ? v.join(', ') : v }}
          </el-descriptions-item>
        </el-descriptions>
        <el-divider>Request Schema</el-divider>
        <pre style="background:#f5f5f5; padding:12px; border-radius:4px; overflow:auto; font-size:12px">{{ JSON.stringify(selectedSchema.params_schema, null, 2) }}</pre>
        <el-divider>Query Schema</el-divider>
        <pre style="background:#f5f5f5; padding:12px; border-radius:4px; overflow:auto; font-size:12px">{{ JSON.stringify(selectedSchema.query_schema, null, 2) }}</pre>
        <el-divider>Response Schema</el-divider>
        <pre style="background:#f5f5f5; padding:12px; border-radius:4px; overflow:auto; font-size:12px">{{ JSON.stringify(selectedSchema.response_schema, null, 2) }}</pre>
      </template>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { schemasApi } from '../api/index.js'

const schemas = ref([])
const loading = ref(false)
const analyzingAll = ref(false)
const drawerVisible = ref(false)
const selectedSchema = ref(null)

async function loadSchemas() {
  loading.value = true
  try {
    schemas.value = await schemasApi.list()
  } finally {
    loading.value = false
  }
}

async function analyze(row) {
  row._analyzing = true
  try {
    const res = await schemasApi.analyze(row.id)
    ElMessage.success('Analysis complete')
    row.analysis = res.analysis
    row.status = 'analyzed'
    row._analyzing = false
  } catch (e) {
    ElMessage.error(e)
    row._analyzing = false
  }
}

async function generateCases(row) {
  row._generating = true
  try {
    const res = await schemasApi.generateCases(row.id)
    ElMessage.success(`Generated ${res.created} test cases`)
    row.status = 'cases_generated'
    row._generating = false
  } catch (e) {
    ElMessage.error(e)
    row._generating = false
  }
}

async function analyzeAll() {
  analyzingAll.value = true
  try {
    const res = await schemasApi.analyzeAll()
    const ok = res.results.filter((r) => r.ok).length
    ElMessage.success(`Analyzed ${ok} schemas`)
    loadSchemas()
  } catch (e) {
    ElMessage.error(e)
  } finally {
    analyzingAll.value = false
  }
}

function viewSchema(row) {
  selectedSchema.value = row
  drawerVisible.value = true
}

function methodType(m) {
  return { GET: '', POST: 'success', PUT: 'warning', DELETE: 'danger', PATCH: 'info' }[m] || ''
}

function statusType(s) {
  return { captured: 'info', analyzed: 'warning', cases_generated: 'success' }[s] || ''
}

onMounted(loadSchemas)
</script>
