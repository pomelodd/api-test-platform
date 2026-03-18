<template>
  <el-container style="height: 100vh">
    <el-aside width="200px" style="background: #001529">
      <div class="logo">API Test Platform</div>
      <el-menu
        :default-active="route.path"
        router
        background-color="#001529"
        text-color="#a6adb4"
        active-text-color="#fff"
      >
        <el-menu-item index="/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>Dashboard</span>
        </el-menu-item>
        <el-menu-item index="/captures">
          <el-icon><Collection /></el-icon>
          <span>API Captures</span>
        </el-menu-item>
        <el-menu-item index="/schemas">
          <el-icon><Document /></el-icon>
          <span>API Schemas</span>
        </el-menu-item>
        <el-menu-item index="/test-cases">
          <el-icon><List /></el-icon>
          <span>Test Cases</span>
        </el-menu-item>
        <el-menu-item index="/test-runs">
          <el-icon><VideoPlay /></el-icon>
          <span>Test Runs</span>
        </el-menu-item>
        <el-menu-item index="/settings">
          <el-icon><Setting /></el-icon>
          <span>Settings</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header style="background:#fff; border-bottom:1px solid #eee; display:flex; align-items:center;">
        <h2 style="margin:0; font-size:18px">{{ route.meta.title }}</h2>
      </el-header>
      <el-main style="background:#f5f5f5; overflow-y:auto">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRoute } from 'vue-router'
const route = useRoute()
</script>

<style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
.logo {
  color: white;
  font-weight: bold;
  font-size: 14px;
  padding: 16px;
  border-bottom: 1px solid #1a2a3a;
  white-space: nowrap;
  overflow: hidden;
}
</style>
