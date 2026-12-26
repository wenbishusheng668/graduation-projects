<!--<template>-->
<!--  <div class="layout">-->
<!--    <el-container v-if="!$route.meta.noLayout" class="container">-->
<!--      <el-aside class="aside">-->
<!--        <div class="head">-->
<!--          <div>-->
<!--            <img src="/icon/computer.png" alt="logo">-->
<!--            <span>可视化系统</span>-->
<!--          </div>-->
<!--        </div>-->
<!--        <div class="line"/>-->
<!--        <el-menu-->
<!--          background-color="#222832"-->
<!--          text-color="#fff"-->
<!--          :router="true"-->
<!--          :default-openeds="state.defaultOpen"-->
<!--          :default-active='state.currentPath'-->
<!--        >-->
<!--          <el-sub-menu index="1">-->
<!--            <template #title>-->
<!--              <span>数据介绍</span>-->
<!--            </template>-->
<!--            <el-menu-item-group>-->
<!--              <el-menu-item index="/v/main">-->
<!--                <el-icon></el-icon>-->
<!--                首页-->
<!--              </el-menu-item>-->
<!--              <el-menu-item index="/v/file">-->
<!--                <el-icon></el-icon>-->
<!--                数据详情-->
<!--              </el-menu-item>-->
<!--            </el-menu-item-group>-->
<!--          </el-sub-menu>-->
<!--          <el-sub-menu index="2">-->
<!--            <template #title>-->
<!--              <span>可视化展示</span>-->
<!--            </template>-->
<!--            <el-menu-item-group>-->
<!--              <el-menu-item index="/v/cloud">-->
<!--                <el-icon></el-icon>-->
<!--                词云图-->
<!--              </el-menu-item>-->
<!--              <el-menu-item index="/v/pie">-->
<!--                <el-icon></el-icon>-->
<!--                饼图-->
<!--              </el-menu-item>-->
<!--              <el-menu-item index="/v/bar">-->
<!--                <el-icon></el-icon>-->
<!--                柱状图-->
<!--              </el-menu-item>-->
<!--              <el-menu-item index="/v/box">-->
<!--                <el-icon></el-icon>-->
<!--                雷达图-->
<!--              </el-menu-item>-->
<!--              <el-menu-item index="/v/hotmap">-->
<!--                <el-icon></el-icon>-->
<!--                折线图-->
<!--              </el-menu-item>-->
<!--            </el-menu-item-group>-->
<!--          </el-sub-menu>-->
<!--          <el-sub-menu index="3">-->
<!--            <template #title>-->
<!--              <span>模型预测分析</span>-->
<!--            </template>-->
<!--            <el-menu-item-group>-->
<!--              <el-menu-item index="/v/predict">-->
<!--                <el-icon></el-icon>-->
<!--                模型预测-->
<!--              </el-menu-item>-->
<!--              <el-menu-item index="/v/chat">-->
<!--                <el-icon></el-icon>-->
<!--                聊天管理-->
<!--              </el-menu-item>-->
<!--            </el-menu-item-group>-->
<!--          </el-sub-menu>-->
<!--          <el-sub-menu index="4">-->
<!--            <template #title>-->
<!--              <span>登陆管理</span>-->
<!--            </template>-->
<!--            <el-menu-item-group>-->
<!--              <el-menu-item index="/login">-->
<!--                <el-icon></el-icon>-->
<!--                退出登录-->
<!--              </el-menu-item>-->
<!--            </el-menu-item-group>-->
<!--          </el-sub-menu>-->
<!--        </el-menu>-->
<!--      </el-aside>-->
<!--      <el-container class="content">-->
<!--        <Header/>-->
<!--        <div class="main">-->
<!--          <router-view/>-->
<!--        </div>-->
<!--        <Footer/>-->
<!--      </el-container>-->
<!--    </el-container>-->
<!--    <el-container v-else class="container">-->
<!--      <router-view/>-->
<!--    </el-container>-->
<!--  </div>-->
<!--</template>-->

<!--<script setup>-->
<!--import {reactive} from 'vue'-->
<!--import Header from '@/components/Header.vue'-->
<!--import Footer from '@/components/Footer.vue'-->
<!--import {useRoute} from "vue-router";-->

<!--const state = reactive({-->
<!--  showMenu: true,-->
<!--  defaultOpen: ['1', '2', '3', '4'],-->
<!--  currentPath: '/login  ',-->
<!--})-->
<!--const $route = useRoute();-->
<!--</script>-->

<!--<style scoped>-->
<!--.layout {-->
<!--  min-height: 100vh;-->
<!--  background-color: #ffffff;-->
<!--}-->

<!--.container {-->
<!--  display: flex;-->
<!--  width: 100%;-->
<!--  height: 100vh;-->
<!--  position: fixed;-->
<!--  top: 0;-->
<!--  left: 0;-->
<!--}-->

<!--.aside {-->
<!--  width: 200px !important;-->
<!--  background-color: #222832;-->
<!--  flex-shrink: 0;-->
<!--  position: relative;-->
<!--  z-index: 1;-->
<!--}-->

<!--.head {-->
<!--  display: flex;-->
<!--  align-items: center;-->
<!--  justify-content: center;-->
<!--  height: 50px;-->
<!--}-->

<!--.head > div {-->
<!--  display: flex;-->
<!--  align-items: center;-->
<!--}-->

<!--.head img {-->
<!--  width: 30px;-->
<!--  height: 30px;-->
<!--  margin-right: 10px;-->
<!--}-->

<!--.head span {-->
<!--  font-size: 20px;-->
<!--  color: #ffffff;-->
<!--}-->

<!--.line {-->
<!--  border-top: 1px solid hsla(0, 0%, 100%, .05);-->
<!--  border-bottom: 1px solid rgba(0, 0, 0, .2);-->
<!--}-->

<!--.content {-->
<!--  flex: 1;-->
<!--  display: flex;-->
<!--  flex-direction: column;-->
<!--  height: 100vh;-->
<!--  overflow: hidden;-->
<!--}-->

<!--.main {-->
<!--  flex: 1;-->
<!--  overflow: auto;-->
<!--  padding: 10px;-->
<!--  box-sizing: border-box;-->
<!--  height: calc(100vh - 100px);-->
<!--}-->
<!--</style>-->

<!--<style>-->
<!--body {-->
<!--  padding: 0;-->
<!--  margin: 0;-->
<!--  box-sizing: border-box;-->
<!--  overflow: hidden;-->
<!--}-->

<!--.el-menu {-->
<!--  border-right: none !important;-->
<!--}-->

<!--.el-submenu {-->
<!--  border-top: 1px solid hsla(0, 0%, 100%, .05);-->
<!--  border-bottom: 1px solid rgba(0, 0, 0, .2);-->
<!--}-->

<!--.el-submenu:first-child {-->
<!--  border-top: none;-->
<!--}-->

<!--.el-submenu [class^="el-icon-"] {-->
<!--  vertical-align: -1px !important;-->
<!--}-->

<!--a {-->
<!--  color: #409eff;-->
<!--  text-decoration: none;-->
<!--}-->

<!--.el-pagination {-->
<!--  text-align: center;-->
<!--  margin-top: 20px;-->
<!--}-->

<!--.el-popper__arrow {-->
<!--  display: none;-->
<!--}-->
<!--</style>-->
<template>
  <div class="layout">
    <el-container v-if="!$route.meta.noLayout" class="container">
      <el-aside class="aside">
        <div class="head">
          <div>
            <img src="/icon/computer.png" alt="logo">
            <span>可视化系统</span>
          </div>
        </div>
        <div class="line"/>
        <el-menu
          background-color="#ffffff"
          text-color="#606266"
          active-text-color="#409EFF"
          :router="true"
          :default-openeds="state.defaultOpen"
          :default-active='state.currentPath'
        >
          <el-sub-menu index="1" popper-class="custom-submenu-popup">
            <template #title>
              <span>数据介绍</span>
            </template>
            <el-menu-item-group>
              <el-menu-item index="/v/main">
                首页
              </el-menu-item>
              <el-menu-item index="/v/file">
                数据详情
              </el-menu-item>
            </el-menu-item-group>
          </el-sub-menu>
          <el-sub-menu index="2" popper-class="custom-submenu-popup">
            <template #title>
              <span>可视化展示</span>
            </template>
            <el-menu-item-group>
              <el-menu-item index="/v/cloud">
                柱状图
              </el-menu-item>
              <el-menu-item index="/v/pie">
                散点图
              </el-menu-item>
              <el-menu-item index="/v/box">
                雷达图
              </el-menu-item>
              <el-menu-item index="/v/hotmap">
                折线图
              </el-menu-item>
            </el-menu-item-group>
          </el-sub-menu>
          <el-sub-menu index="3" popper-class="custom-submenu-popup">
            <template #title>
              <span>模型预测分析</span>
            </template>
            <el-menu-item-group>
              <el-menu-item index="/v/chat">
                聊天管理
              </el-menu-item>
            </el-menu-item-group>
          </el-sub-menu>
          <el-sub-menu index="4" popper-class="custom-submenu-popup">
            <template #title>
              <span>登陆管理</span>
            </template>
            <el-menu-item-group>
              <el-menu-item index="/login">
                退出登录
              </el-menu-item>
            </el-menu-item-group>
          </el-sub-menu>
        </el-menu>
      </el-aside>
      <el-container class="content">
        <Header/>
        <div class="main">
          <router-view/>
        </div>
        <Footer/>
      </el-container>
    </el-container>
    <el-container v-else class="container">
      <router-view/>
    </el-container>
  </div>
</template>

<script setup>
import { reactive } from 'vue'
import Header from '@/components/Header.vue'
import Footer from '@/components/Footer.vue'
import { useRoute } from "vue-router";

const state = reactive({
  showMenu: true,
  defaultOpen: ['1', '2', '3', '4'],
  currentPath: useRoute().path || '/v/main',
})
const $route = useRoute();
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background-color: #ffffff;
}

.container {
  display: flex;
  width: 100%;
  height: 100vh;
  position: fixed;
  top: 0;
  left: 0;
}

.aside {
  width: 220px !important;
  background-color: #ffffff;
  flex-shrink: 0;
  position: relative;
  z-index: 10;
  box-shadow: 0 0 15px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.head {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 60px;
  background-color: #409EFF;
}

.head > div {
  display: flex;
  align-items: center;
}

.head img {
  width: 28px;
  height: 28px;
  margin-right: 12px;
  filter: brightness(1.2);
}

.head span {
  font-size: 18px;
  font-weight: 500;
  color: #ffffff;
  letter-spacing: 0.5px;
}

.line {
  border-top: 1px solid rgba(0, 0, 0, 0.05);
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.content {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
  background-color: #f5f7fa;
}

.main {
  flex: 1;
  overflow: auto;
  padding: 16px;
  box-sizing: border-box;
  height: calc(100vh - 100px);
}
</style>

<style>
body {
  padding: 0;
  margin: 0;
  box-sizing: border-box;
  overflow: hidden;
  font-family: 'PingFang SC', 'Helvetica Neue', Helvetica, 'Microsoft YaHei', Arial, sans-serif;
}

.el-menu {
  border-right: none !important;
}

.el-sub-menu__title {
  display: flex !important;
  align-items: center !important;
  height: 50px !important;
  font-size: 14px !important;
  padding-left: 20px !important;
}

.el-sub-menu__title:hover {
  background-color: #f5f7fa !important;
}

.el-menu-item {
  display: flex !important;
  align-items: center !important;
  height: 45px !important;
  font-size: 14px !important;
  padding-left: 40px !important;
}

.el-menu-item.is-active {
  background-color: #ecf5ff !important;
  color: #409EFF !important;
}

.el-menu-item:hover {
  background-color: #f5f7fa !important;
}

.el-sub-menu {
  border-top: 1px solid rgba(0, 0, 0, 0.05);
  border-bottom: 1px solid rgba(0, 0, 0, 0.05);
}

.el-sub-menu:first-child {
  border-top: none;
}

.custom-submenu-popup {
  background-color: #ffffff !important;
  border: 1px solid #ebeef5 !important;
  border-radius: 4px !important;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1) !important;
}

.custom-submenu-popup .el-menu-item {
  background-color: #ffffff !important;
  color: #606266 !important;
}

.custom-submenu-popup .el-menu-item:hover {
  background-color: #f5f7fa !important;
}

.custom-submenu-popup .el-menu-item.is-active {
  background-color: #ecf5ff !important;
  color: #409EFF !important;
}

a {
  color: #409EFF;
  text-decoration: none;
}

.el-pagination {
  text-align: center;
  margin-top: 20px;
}

.el-popper__arrow {
  display: none !important;
}
</style>
