<template>
  <div style="max-width:600px">
    <el-card header="LLM Configuration">
      <el-form :model="form" label-width="120px" v-loading="loading">
        <el-form-item label="API Key">
          <el-input
            v-model="form.api_key"
            :type="showKey ? 'text' : 'password'"
            placeholder="sk-..."
          >
            <template #append>
              <el-button @click="showKey = !showKey">
                <el-icon><View v-if="showKey" /><Hide v-else /></el-icon>
              </el-button>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="Base URL">
          <el-input v-model="form.base_url" placeholder="https://api.openai.com/v1" />
        </el-form-item>
        <el-form-item label="Model">
          <el-input v-model="form.model" placeholder="gpt-4o-mini" />
          <div style="margin-top:4px; color:#999; font-size:12px">
            Any OpenAI-compatible model ID
          </div>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveSettings" :loading="saving">Save</el-button>
          <el-button @click="testConnection" :loading="testing" style="margin-left:8px">
            Test Connection
          </el-button>
        </el-form-item>
      </el-form>

      <el-alert
        v-if="testResult"
        :type="testResult.ok ? 'success' : 'error'"
        :title="testResult.ok ? 'Connection successful!' : 'Connection failed'"
        :description="testResult.message"
        show-icon
        style="margin-top:8px"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { settingsApi } from '../api/index.js'

const form = ref({ api_key: '', base_url: '', model: '' })
const loading = ref(false)
const saving = ref(false)
const testing = ref(false)
const showKey = ref(false)
const testResult = ref(null)

async function loadSettings() {
  loading.value = true
  try {
    form.value = await settingsApi.get()
  } finally {
    loading.value = false
  }
}

async function saveSettings() {
  saving.value = true
  try {
    await settingsApi.save(form.value)
    ElMessage.success('Settings saved')
  } catch (e) {
    ElMessage.error(e)
  } finally {
    saving.value = false
  }
}

async function testConnection() {
  testing.value = true
  testResult.value = null
  try {
    const res = await settingsApi.testConnection()
    testResult.value = { ok: res.ok, message: JSON.stringify(res.result) }
  } catch (e) {
    testResult.value = { ok: false, message: String(e) }
  } finally {
    testing.value = false
  }
}

onMounted(loadSettings)
</script>
