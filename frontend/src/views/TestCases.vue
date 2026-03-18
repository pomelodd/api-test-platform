<template>
  <div>
    <div style="display:flex; gap:8px; margin-bottom:16px; flex-wrap:wrap; align-items:center">
      <el-select v-model="filterSchema" placeholder="All Schemas" clearable style="width:200px" @change="loadCases">
        <el-option v-for="s in schemas" :key="s.id" :label="s.method + ' ' + s.path" :value="s.id" />
      </el-select>
      <el-select v-model="filterCategory" placeholder="All Categories" clearable style="width:160px" @change="loadCases">
        <el-option v-for="c in categories" :key="c" :label="c" :value="c" />
      </el-select>
      <el-button @click="loadCases"><el-icon><Refresh /></el-icon> Refresh</el-button>
      <el-button type="danger" plain :disabled="!selected.length" @click="batchDelete">
        Delete Selected ({{ selected.length }})
      </el-button>
    </div>

    <el-card>
      <el-table
        :data="cases"
        stripe border size="small"
        v-loading="loading"
        @selection-change="selected = $event"
      >
        <el-table-column type="selection" width="40" />
        <el-table-column prop="name" label="Name" min-width="180" show-overflow-tooltip />
        <el-table-column label="Category" width="130">
          <template #default="{ row }">
            <el-tag :type="categoryType(row.category)" size="small">{{ row.category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Method" width="80">
          <template #default="{ row }">
            <el-tag :type="methodType(row.method)" size="small">{{ row.method }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="path" label="Path" min-width="160" show-overflow-tooltip />
        <el-table-column prop="expected_status" label="Exp. Status" width="100" />
        <el-table-column label="Enabled" width="80">
          <template #default="{ row }">
            <el-switch :model-value="!!row.enabled" @change="toggleEnabled(row, $event)" />
          </template>
        </el-table-column>
        <el-table-column label="Actions" width="130" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="editCase(row)">Edit</el-button>
            <el-popconfirm title="Delete this case?" @confirm="deleteOne(row.id)">
              <template #reference>
                <el-button size="small" type="danger">Del</el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Edit Dialog -->
    <el-dialog v-model="editVisible" title="Edit Test Case" width="700px">
      <el-form :model="editForm" label-width="140px" size="small">
        <el-form-item label="Name"><el-input v-model="editForm.name" /></el-form-item>
        <el-form-item label="Category">
          <el-select v-model="editForm.category">
            <el-option v-for="c in categories" :key="c" :label="c" :value="c" />
          </el-select>
        </el-form-item>
        <el-form-item label="Description"><el-input v-model="editForm.description" type="textarea" :rows="2" /></el-form-item>
        <el-form-item label="Method">
          <el-select v-model="editForm.method" style="width:120px">
            <el-option v-for="m in methods" :key="m" :label="m" :value="m" />
          </el-select>
        </el-form-item>
        <el-form-item label="Path"><el-input v-model="editForm.path" /></el-form-item>
        <el-form-item label="Expected Status"><el-input-number v-model="editForm.expected_status" :min="100" :max="599" /></el-form-item>
        <el-form-item label="Request Body (JSON)">
          <el-input v-model="editForm.bodyText" type="textarea" :rows="4" />
        </el-form-item>
        <el-form-item label="Expected Contains">
          <el-input v-model="editForm.containsText" placeholder='["key1", "key2"]' />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">Cancel</el-button>
        <el-button type="primary" @click="saveEdit">Save</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { testCasesApi, schemasApi } from '../api/index.js'

const cases = ref([])
const schemas = ref([])
const loading = ref(false)
const filterSchema = ref(null)
const filterCategory = ref(null)
const selected = ref([])
const editVisible = ref(false)
const editForm = ref({})
const editingId = ref(null)

const categories = ['normal', 'param_validation', 'boundary', 'permission', 'business']
const methods = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']

async function loadCases() {
  loading.value = true
  try {
    const params = {}
    if (filterSchema.value) params.schema_id = filterSchema.value
    if (filterCategory.value) params.category = filterCategory.value
    cases.value = await testCasesApi.list(params)
  } finally {
    loading.value = false
  }
}

async function toggleEnabled(row, val) {
  await testCasesApi.update(row.id, { enabled: val ? 1 : 0 })
  row.enabled = val ? 1 : 0
}

function editCase(row) {
  editingId.value = row.id
  editForm.value = {
    name: row.name,
    category: row.category,
    description: row.description,
    method: row.method,
    path: row.path,
    expected_status: row.expected_status,
    bodyText: JSON.stringify(row.body || {}, null, 2),
    containsText: JSON.stringify(row.expected_contains || []),
  }
  editVisible.value = true
}

async function saveEdit() {
  try {
    const body = JSON.parse(editForm.value.bodyText || '{}')
    const contains = JSON.parse(editForm.value.containsText || '[]')
    await testCasesApi.update(editingId.value, {
      ...editForm.value,
      body,
      expected_contains: contains,
    })
    ElMessage.success('Saved')
    editVisible.value = false
    loadCases()
  } catch (e) {
    ElMessage.error('Invalid JSON or save failed: ' + e)
  }
}

async function deleteOne(id) {
  await testCasesApi.delete(id)
  loadCases()
}

async function batchDelete() {
  const ids = selected.value.map((r) => r.id)
  await testCasesApi.batchDelete(ids)
  ElMessage.success(`Deleted ${ids.length} cases`)
  loadCases()
}

function categoryType(c) {
  return { normal: 'success', param_validation: 'warning', boundary: 'info', permission: 'danger', business: '' }[c] || ''
}
function methodType(m) {
  return { GET: '', POST: 'success', PUT: 'warning', DELETE: 'danger', PATCH: 'info' }[m] || ''
}

onMounted(async () => {
  schemas.value = await schemasApi.list()
  loadCases()
})
</script>
