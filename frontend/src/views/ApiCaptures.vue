<template>
  <div>
    <div style="display:flex; gap:8px; margin-bottom:16px; flex-wrap:wrap">
      <el-button type="primary" @click="showImport = true">
        <el-icon><Upload /></el-icon> Import Captures
      </el-button>
      <el-button type="success" @click="normalize" :loading="normalizing">
        <el-icon><Operation /></el-icon> Normalize
      </el-button>
      <el-button @click="loadCaptures">
        <el-icon><Refresh /></el-icon> Refresh
      </el-button>
      <el-switch v-model="showFiltered" active-text="Show Filtered" @change="loadCaptures" />
      <el-popconfirm title="Clear all captures?" @confirm="clearAll">
        <template #reference>
          <el-button type="danger" plain>
            <el-icon><Delete /></el-icon> Clear All
          </el-button>
        </template>
      </el-popconfirm>
    </div>

    <el-card>
      <el-table :data="captures" stripe border size="small" v-loading="loading">
        <el-table-column label="Method" width="80">
          <template #default="{ row }">
            <el-tag :type="methodType(row.method)" size="small">{{ row.method }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="path" label="Path" min-width="200" show-overflow-tooltip />
        <el-table-column prop="host" label="Host" width="180" show-overflow-tooltip />
        <el-table-column label="Status" width="70">
          <template #default="{ row }">
            <el-tag :type="row.response_status >= 400 ? 'danger' : 'success'" size="small">
              {{ row.response_status }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="Filtered" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.is_filtered" type="warning" size="small">Yes</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="user_action" label="User Action" min-width="150" show-overflow-tooltip />
        <el-table-column prop="created_at" label="Created" width="160" />
      </el-table>
      <el-pagination
        style="margin-top:12px; justify-content:flex-end; display:flex"
        v-model:current-page="page"
        :page-size="perPage"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="loadCaptures"
      />
    </el-card>

    <!-- Import Dialog -->
    <el-dialog v-model="showImport" title="Import Captures" width="700px">
      <el-tabs v-model="importTab">
        <el-tab-pane label="Paste JSON" name="text">
          <el-input
            v-model="importText"
            type="textarea"
            :rows="14"
            placeholder='Paste JSON array of captures here...'
          />
        </el-tab-pane>
        <el-tab-pane label="Upload File" name="file">
          <el-upload
            drag
            accept=".json"
            :auto-upload="false"
            :on-change="onFileChange"
            :file-list="fileList"
          >
            <el-icon class="el-icon--upload"><upload-filled /></el-icon>
            <div class="el-upload__text">Drop JSON file here or <em>click to upload</em></div>
          </el-upload>
        </el-tab-pane>
      </el-tabs>
      <template #footer>
        <el-button @click="showImport = false">Cancel</el-button>
        <el-button type="primary" @click="doImport" :loading="importing">Import</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { capturesApi } from '../api/index.js'

const captures = ref([])
const total = ref(0)
const page = ref(1)
const perPage = 50
const loading = ref(false)
const showFiltered = ref(false)
const normalizing = ref(false)
const showImport = ref(false)
const importTab = ref('text')
const importText = ref('')
const fileList = ref([])
const importing = ref(false)

async function loadCaptures() {
  loading.value = true
  try {
    const res = await capturesApi.list({ page: page.value, per_page: perPage, show_filtered: showFiltered.value })
    captures.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

async function normalize() {
  normalizing.value = true
  try {
    const res = await capturesApi.normalize()
    ElMessage.success(`Normalized: ${res.grouped} grouped, ${res.filtered} filtered, ${res.schemas_created} schemas created`)
    loadCaptures()
  } catch (e) {
    ElMessage.error(e)
  } finally {
    normalizing.value = false
  }
}

async function clearAll() {
  await capturesApi.clear()
  ElMessage.success('Cleared')
  loadCaptures()
}

function onFileChange(file) {
  const reader = new FileReader()
  reader.onload = (e) => { importText.value = e.target.result }
  reader.readAsText(file.raw)
}

async function doImport() {
  try {
    const data = JSON.parse(importText.value)
    importing.value = true
    const res = await capturesApi.import(data)
    ElMessage.success(`Imported ${res.inserted} captures`)
    showImport.value = false
    importText.value = ''
    fileList.value = []
    loadCaptures()
  } catch (e) {
    ElMessage.error(typeof e === 'string' ? e : 'Invalid JSON or import failed')
  } finally {
    importing.value = false
  }
}

function methodType(m) {
  return { GET: '', POST: 'success', PUT: 'warning', DELETE: 'danger', PATCH: 'info' }[m] || ''
}

onMounted(loadCaptures)
</script>
