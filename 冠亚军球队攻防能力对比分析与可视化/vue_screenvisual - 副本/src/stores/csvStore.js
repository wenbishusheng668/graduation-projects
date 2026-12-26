// import { defineStore } from 'pinia'
// import { ref } from 'vue'
//
// export const useCsvStore = defineStore('csv', () => {
//   const csvData = ref([])       // 存储解析后的CSV数据
//   const csvHeaders = ref([])    // CSV表头数据
//   const fileInfo = ref({        // 文件基本信息
//     name: '',
//     size: 0,
//     lastModified: 0
//   })
//
//   return { csvData, csvHeaders, fileInfo }
// })
import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useCsvStore = defineStore('csv', () => {
  const csvData = ref([])
  const csvHeaders = ref([])
  const fileInfo = ref({
    name: '',
    size: 0,
    lastModified: 0
  })

  const getPaginatedData = (page, size) => {
    const start = (page - 1) * size
    return csvData.value.slice(start, start + size)
  }

  return {
    csvData,
    csvHeaders,
    fileInfo,
    getPaginatedData
  }
}, {
  persist: {
    storage: sessionStorage,
    paths: ['csvData', 'csvHeaders', 'fileInfo'],
    afterRestore: (ctx) => {
      if (ctx.store.csvData.length > 5000) {
        ctx.store.csvData = []
        ctx.store.fileInfo = {}
        console.warn('自动清理大数据集防止内存溢出')
      }
    }
  }
})
