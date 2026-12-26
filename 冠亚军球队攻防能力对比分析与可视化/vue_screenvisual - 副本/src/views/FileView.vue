<template>
  <div class="csv-importer-container">
    <!-- 上传区域 -->
    <el-card class="upload-section">
      <template #header>
        <div class="section-header">
          <span class="section-title">📁 CSV 文件导入</span>
          <div class="header-actions">
            <el-tag type="warning" size="large">最大支持100MB</el-tag>
            <el-button
              type="primary"
              size="large"
              @click="triggerFileSelect"
              :loading="uploading"
              class="action-button"
            >
              <el-icon class="el-icon--left">
                <Upload/>
              </el-icon>
              {{ uploading ? '上传中...' : '选择文件' }}
            </el-button>
          </div>
        </div>
      </template>

      <!-- 文件选择区域 -->
      <div class="file-selector">
        <input
          type="file"
          ref="fileInput"
          accept=".csv"
          @change="handleFileSelect"
          class="hidden-input"
        >
        <div class="file-info">
          <el-text type="info" v-if="!selectedFile">未选择任何文件</el-text>
          <div v-else class="selected-file">
            <el-icon>
              <Document/>
            </el-icon>
            <span class="file-name">{{ selectedFile.name }}</span>
            <el-text type="info" size="small">
              ({{ (selectedFile.size / 1024 / 1024).toFixed(2) }}MB)
            </el-text>
          </div>
        </div>
        <el-progress
          v-if="uploading"
          :percentage="uploadProgress"
          :stroke-width="16"
          status="success"
          class="upload-progress"
          striped
          striped-flow
        />
      </div>
    </el-card>

    <!-- 数据展示区域 -->
    <el-card class="data-section" v-if="csvData.length > 0">
      <template #header>
        <div class="section-header">
          <div class="data-header-left">
            <span class="section-title">📊 数据预览</span>
            <el-tag type="success">共 {{ csvData.length }} 条记录</el-tag>
                      </div>
            <!--          <el-pagination-->
            <!--            v-model:current-page="currentPage"-->
            <!--            :page-size="pageSize"-->
            <!--            :total="csvData.length"-->
            <!--            :page-sizes="[10, 20, 50, 100]"-->
            <!--            background-->
            <!--            layout="total, sizes, prev, pager, next"-->
            <!--          />-->
                    </div>
      </template>

      <!-- 数据表格 -->
      <div class="table-container">
        <el-table
          :data="paginatedData"
          stripe
          border
          height="calc(100vh - 380px)"
          v-loading="parsing"
          style="width: 100%"
          empty-text="暂无数据"
          @sort-change="handleSort"
        >
          <el-table-column
            v-for="(header, index) in csvHeaders"
            :key="index"
            :prop="header"
            :label="header"
            sortable
            min-width="160"
            show-overflow-tooltip
          >
            <template #default="{ row }">
              <span :class="{ 'empty-cell': !row[header] }">
                {{ row[header] || '--' }}
              </span>
            </template>
          </el-table-column>
        </el-table>
      </div>

      <!-- 分页底部 -->
      <div class="table-footer" v-if="csvData.length > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="csvData.length"
          :page-sizes="[10, 20, 50, 100]"
          background
          layout="total, sizes, prev, pager, next, jumper"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import {ref, computed} from 'vue'
import axios from 'axios'
import Papa from 'papaparse'
import {ElMessage} from 'element-plus'
import {Document, Upload} from '@element-plus/icons-vue'
import {useCsvStore} from '@/stores/csvStore'
import {storeToRefs} from 'pinia'

const csvStore = useCsvStore()
const {csvData, csvHeaders, fileInfo} = storeToRefs(csvStore)
// 配置参数
const pageSize = ref(10)
const currentPage = ref(1)
// const csvHeaders = ref([])
// const csvData = ref([])
const parsing = ref(false)
const uploading = ref(false)
const uploadProgress = ref(0)
const selectedFile = ref(null)
const fileInput = ref(null)

// 计算属性
const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  return csvData.value.slice(start, start + pageSize.value)
})

// 方法定义
const triggerFileSelect = () => fileInput.value.click()

// const handleFileSelect = async (e) => {
//   const file = e.target.files[0]
//   if (!validateFile(file)) return
//
//   selectedFile.value = file
//   await Promise.all([parseCSV(file), uploadFile(file)])
// }
const handleFileSelect = async (e) => {
  const file = e.target.files[0]
  if (!validateFile(file)) return

  // 更新文件基本信息
  fileInfo.value = {
    name: file.name,
    size: file.size,
    lastModified: file.lastModified
  }

  // 解析文件并存储到store
  await parseCSV(file)
  selectedFile.value = file
  await Promise.all([parseCSV(file), uploadFile(file)])
}
const validateFile = (file) => {
  if (!file) return false
  if (!file.name.endsWith('.csv')) {
    ElMessage.error('仅支持CSV格式文件')
    return false
  }
  if (file.size > 100 * 1024 * 1024) {
    ElMessage.error('文件大小超过100MB限制')
    return false
  }
  return true
}

const parseCSV = (file) => {
  parsing.value = true
  return new Promise((resolve) => {
    Papa.parse(file, {
      encoding: 'UTF-8',
      delimiter: '', // 自动检测分隔符
      newline: '',   // 自动检测换行符
      header: true,  // 使用数据第一行作为header
      transformHeader: h => h.trim(),
      skipEmptyLines: true, // 跳过空行
      complete: (results) => {
        csvHeaders.value = results.meta.fields || []
        csvData.value = results.data
        parsing.value = false
        resolve()
      },
      error: (err) => {
        ElMessage.error(`解析失败: ${err.message}`)
        parsing.value = false
      }
    })
  })
}
// 编码处理工具函数
const readFileAsArrayBuffer = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = (e) => resolve(e.target.result)
    reader.onerror = reject
    reader.readAsArrayBuffer(file)
  })
}
const uploadFile = async (file) => {
  const formData = new FormData()
  formData.append('file', file)

  try {
    uploading.value = true
    await axios.post('http://localhost:8000/api/upload-csv/', formData, {
      headers: {'Content-Type': 'multipart/form-data'},
      onUploadProgress: (e) => {
        uploadProgress.value = Math.round((e.loaded * 100) / e.total)
      }
    })
    ElMessage.success('文件上传成功')
  } catch (err) {
    ElMessage.error(`上传失败: ${err.response?.data?.message || err.message}`)
  } finally {
    uploading.value = false
  }
}

const handleSort = ({column, prop, order}) => {
  csvData.value.sort((a, b) => {
    const valA = a[prop] ?? ''
    const valB = b[prop] ?? ''
    return order === 'ascending'
      ? valA.localeCompare(valB)
      : valB.localeCompare(valA)
  })
}

</script>

<style lang="scss" scoped>
.csv-importer-container {
  padding: 24px;
  max-width: 1600px;
  margin: 0 auto;
}

.upload-section {
  margin-bottom: 24px;

  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .header-actions {
      display: flex;
      gap: 12px;
      align-items: center;
    }
  }

  .file-selector {
    .file-info {
      margin: 16px 0;
      padding: 8px;
      border: 1px dashed var(--el-border-color);
      border-radius: 8px;

      .selected-file {
        display: flex;
        align-items: center;
        gap: 8px;
        color: var(--el-text-color-primary);

        .file-name {
          max-width: 480px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
      }
    }
  }

  .upload-progress {
    margin-top: 16px;
    transition: all 0.3s ease;
  }
}

.data-section {
  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 16px;

    .data-header-left {
      display: flex;
      align-items: center;
      gap: 12px;
    }
  }

  .table-container {
    border: 1px solid var(--el-border-color);
    border-radius: 8px;
    overflow: hidden;

    :deep(.el-table) {
      --el-table-header-bg-color: #f8fafc;
      --el-table-border-color: var(--el-border-color);

      th {
        font-weight: 600;

        .cell {
          white-space: nowrap;
        }
      }

      .empty-cell {
        color: var(--el-text-color-secondary);
      }
    }
  }

  .table-footer {
    margin-top: 16px;
    display: flex;
    justify-content: flex-end;
  }
}

.hidden-input {
  display: none;
}

.action-button {
  height: 40px;
}
</style>
