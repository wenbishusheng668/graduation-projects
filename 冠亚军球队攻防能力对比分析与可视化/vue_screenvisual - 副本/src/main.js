import './assets/main.css'

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import zhCn from 'element-plus/dist/locale/zh-cn'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import { ElPagination } from 'element-plus'


const app = createApp(App)

app.use(createPinia())

app.use(router)
app.use(ElementPlus,{
  locale: zhCn, // 配置中文
})
app.component('el-pagination', ElPagination)
app.mount('#app')
