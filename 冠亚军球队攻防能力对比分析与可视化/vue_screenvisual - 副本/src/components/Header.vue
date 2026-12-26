<template>
  <el-breadcrumb :separator-icon="ArrowRight" class="custom-breadcrumb">
    <el-breadcrumb-item
      v-for="(item, index) in history"
      :key=""
      :class="{ 'active': route.path === item.path }"
    >
      <span class="breadcrumb-item">
        <a @click="navigate(item.path)">{{ item.name }}</a>
        <el-tooltip
          v-if="index !== 0"
          effect="dark"
          content="关闭标签页"
          placement="top"
        >
          <el-icon
            class="delete-icon"
            @click.stop="removeHistory(index)"
          >
            <Close />
          </el-icon>
        </el-tooltip>
      </span>
    </el-breadcrumb-item>
  </el-breadcrumb>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowRight, Close } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()

// 初始化历史记录，始终保留首页
const history = ref([
  { path: '/v/main', name: '首页' },
  { path: '/v/file', name: '详情页' },
  { path: '/v/cloud', name: '柱状图' },
  { path: '/v/pie', name: '散点图' },
  { path: '/v/chat', name: '聊天室' },
  {path : '/v/hotmap',name:'折线图'}
]);
// 监听路由变化
watch(() => route.path, (newPath) => {
  // 检查是否已存在该路由
  const exists = history.value.some(item => item.path === newPath)

  // 不存在则添加
  if (!exists) {
    // 获取路由的名称，如果没有则使用路径
    const routeName = route.meta?.title || route.name || newPath.split('/').pop()

    history.value.push({
      path: newPath,
      name: routeName
    })
  }
}, { immediate: true })

// 导航处理
const navigate = (targetPath) => {
  // 如果已经是当前路径，不做处理
  if (route.path === targetPath) return

  router.push(targetPath)
}

// 移除历史记录
const removeHistory = (index) => {
  // 不允许删除首页
  if (index === 0) return

  // 删除该历史记录
  const removedItem = history.value.splice(index, 1)[0]

  // 如果删除的是当前页面，跳转到前一个页面
  if (route.path === removedItem.path) {
    // 找到前一个历史记录
    const prevItem = history.value[index - 1] || history.value[0]
    router.push(prevItem.path)
  }
}
</script>

<style scoped>
.custom-breadcrumb {
  padding: 12px 16px;
  background: #f5f5f5;
  border-radius: 4px;
}

.breadcrumb-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 8px;
  border-radius: 4px;
  transition: all 0.3s;
}

.breadcrumb-item:hover {
  background-color: #e8f4ff;
}

.breadcrumb-item a {
  color: #606266;
  cursor: pointer;
  text-decoration: none;
}

.breadcrumb-item a:hover {
  color: #409eff;
  text-decoration: underline;
}

.delete-icon {
  color: #999;
  cursor: pointer;
  font-size: 12px;
}

.delete-icon:hover {
  color: #f56c6c;
}

.active a {
  color: #409eff;
  font-weight: 500;
}

:deep(.el-breadcrumb__separator) {
  margin: 0 6px;
  color: #c0c4cc;
}
.delete-icon {
  color: #999;
  cursor: pointer;
  font-size: 14px; /* 调大图标 */
  padding: 2px;
  border-radius: 50%;
  transition: all 0.2s;
}
.delete-icon:hover {
  color: #f56c6c;
  background-color: #ffece8;
  transform: scale(1.1);
}
/* 当前页面加强显示 */
.active {
  position: relative;
}
.active::after {
  content: "";
  position: absolute;
  left: 8px;
  right: 8px;
  bottom: -5px;
  height: 2px;
  background-color: #409eff;
  border-radius: 1px;
}

</style>
