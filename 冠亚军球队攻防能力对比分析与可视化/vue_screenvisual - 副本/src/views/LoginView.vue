<!--<template>-->
<!--  <div class="login-container">-->
<!--    <div class="head">-->
<!--      <img class="logo" src="/public/icon/visual.svg" alt="logo"/>-->

<!--      <div class="name">-->
<!--        <div class="title">数据分析可视化系统</div>-->
<!--      </div>-->
<!--    </div>-->
<!--    <el-form :model="userForm" label-width="auto" style="max-width: 600px">-->
<!--      <el-form-item label="账号" prop="username">-->
<!--        <el-input type="text" v-model="userForm.userName" style="width: 240px" placeholder="请输入账号"/>-->
<!--      </el-form-item>-->
<!--      <el-form-item label="密码" prop="password">-->
<!--        <el-input type="text" show-password v-model="userForm.userPassword" style="width: 240px" placeholder="请输入密码"/>-->
<!--      </el-form-item>-->
<!--      <el-form-item>-->
<!--        <el-button style="width: 100%" type="primary" @click="login">登录</el-button>-->
<!--        <el-button style="width: 100%; margin-top: 10px"  @click="router.push('/register')">注册</el-button>-->

<!--      </el-form-item>-->
<!--    </el-form>-->
<!--  </div>-->
<!--</template>-->

<!--<script setup>-->
<!--import {ref} from 'vue'-->
<!--import {useRouter} from 'vue-router'-->
<!--import {ElMessage} from "element-plus";-->
<!--import axios from "axios";-->

<!--const router = useRouter()-->
<!--const userForm = ref({-->
<!--  userName: '',-->
<!--  userPassword: '',-->
<!--  checked: true,-->
<!--  rules: {-->
<!--    userName: [-->
<!--      {required: true, message: '请输入账号', trigger: 'blur'},-->
<!--      {min: 5, max: 20, message: '长度在 5 到 20 个字符', trigger: 'blur'}-->
<!--    ],-->
<!--    userPassword: [-->
<!--      {required: true, message: '请输入密码', trigger: 'blur'},-->
<!--      {min: 5, max: 20, message: '长度在 5 到 20 个字符', trigger: 'blur'}-->
<!--    ]-->
<!--  }-->
<!--})-->
<!--const apiUrl = "http://localhost:8000/api/login/"-->
<!--const login = async () => {-->
<!--  try {-->
<!--    const response = await axios.post(apiUrl, {-->
<!--      userName: userForm.value.userName,  // 字段名与后端一致-->
<!--      userPassword: userForm.value.userPassword-->
<!--    }, {-->
<!--      headers: {-->
<!--        'Content-Type': 'application/json'-->
<!--      }-->
<!--    });-->
<!--    ElMessage.success(response.data.msg);  // 显示后端返回的消息-->
<!--    await router.push("/v/main");-->
<!--  } catch (error) {-->
<!--    // 统一错误消息键名（msg）-->
<!--    const errorMsg = error.response?.data?.msg || "未知错误";-->
<!--    ElMessage.error("登录失败: " + errorMsg);-->
<!--  }-->
<!--};-->

<!--</script>-->

<!--<style scoped>-->
<!--.login-container {-->
<!--  position: absolute;-->
<!--  top: 0;-->
<!--  left: 0;-->
<!--  right: 0;-->
<!--  bottom: 0;-->
<!--  background: url("/image/bg1.png") no-repeat center/cover;-->
<!--  display: flex;-->
<!--  justify-content: center;-->
<!--  align-items: center;-->
<!--}-->

<!--.login-box {-->
<!--  width: 420px;-->
<!--  padding: 40px;-->
<!--  background: rgba(255, 255, 255, 0.95);-->
<!--  border-radius: 12px;-->
<!--  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);-->
<!--}-->

<!--.head {-->
<!--  text-align: center;-->
<!--  margin-bottom: 36px;-->
<!--}-->

<!--.logo {-->
<!--  width: 72px;-->
<!--  height: 72px;-->
<!--  margin-bottom: 16px;-->
<!--}-->

<!--.title {-->
<!--  font-size: 24px;-->
<!--  font-weight: 600;-->
<!--  color: #2c3e50;-->
<!--  letter-spacing: 1px;-->
<!--}-->

<!--::v-deep .el-form-item__label {-->
<!--  font-weight: 500;-->
<!--  color: #606266;-->
<!--}-->

<!--::v-deep .el-input__inner {-->
<!--  height: 44px;-->
<!--  border-radius: 8px;-->
<!--}-->

<!--@media (max-width: 992px) {-->
<!--  .login-box {-->
<!--    width: 80%;-->
<!--    padding: 30px;-->
<!--  }-->
<!--}-->

<!--@media (max-width: 768px) {-->
<!--  .login-container {-->
<!--    padding: 20px;-->
<!--  }-->

<!--  .login-box {-->
<!--    width: 100%;-->
<!--    padding: 24px;-->
<!--  }-->

<!--  .title {-->
<!--    font-size: 20px;-->
<!--  }-->
<!--}-->
<!--</style>-->
<template>
  <div class="login-container">
    <div class="login-box">
      <div class="head">
        <div class="header-content">
          <img class="logo" src="/public/icon/visual.svg" alt="logo"/>
          <div class="title">数据分析可视化系统</div>
        </div>
      </div>

      <el-form :model="userForm" label-width="auto">
        <el-form-item label="账号" prop="name">
          <el-input
            type="text"
            v-model="userForm.name"
            placeholder="请输入账号"
          />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input
            type="text"
            show-password
            v-model="userForm.password"
            placeholder="请输入密码"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="login" class="submit-btn">登录</el-button>
          <el-button @click="router.push('/register')" class="submit-btn">注册</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import axios from 'axios';

const router = useRouter();
const userForm = ref({
  name: '',
  password: '',
});

const apiUrl = "http://localhost:8000/api/login/";

const login = async () => {
  try {
    const response = await axios.post(apiUrl, {
      name: userForm.value.name,
      password: userForm.value.password,
    }, {
      headers: {
        'Content-Type': 'application/json'
      }
    });

    // 打印响应数据（调试用）
    // console.log("登录响应数据:", response.data);

       // 验证后端返回的认证信息
   // 验证响应数据中的 access 字段
    console.log("登录响应数据:", response.data); // 确保有 access 字段
    const userKey = response.data.access;
    if (!userKey) {
      throw new Error("未获取到有效的认证信息");
    }

    // 存储 access token 到 localStorage
    localStorage.setItem('userKey', userKey);

    // 清空表单
    userForm.value.name = '';
    userForm.value.password = '';
    // 强制刷新路由
    await router.replace('/').then(() => {
      router.push("/v/main");
    });

    // 显示登录成功消息
    ElMessage.success(response.data.msg || '登录成功');
    await router.push({ path: '/v/main' }); // 使用对象形式确保路径正确
  } catch (error) {
    console.error("登录失败:", error);
    const errorMsg = error.response?.data?.msg || "未知错误";
    ElMessage.error(`登录失败: ${errorMsg}`);
  }
};
</script>

<style scoped>
.login-container {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url("/image/bg1.png") no-repeat center/cover;
  display: flex;
  justify-content: center;
  align-items: center;
}

.login-box {
  width: 420px;
  padding: 40px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
}

.head {
  margin-bottom: 36px;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
}

.logo {
  width: 48px;
  height: 48px;
}

.title {
  font-size: 24px;
  font-weight: 600;
  color: #2c3e50;
  letter-spacing: 1px;
}

.submit-btn {
  width: 100%;
  margin-top: 10px;
  height: 40px;
  font-size: 16px;
}

:deep(.el-form-item__label) {
  font-weight: 500;
  color: #606266;
}

:deep(.el-input__inner) {
  height: 40px;
  border-radius: 8px;
}

:deep(.el-form-item) {
  margin-bottom: 20px;
}

:deep(.el-input) {
  width: 100%;
}

@media (max-width: 992px) {
  .login-box {
    width: 80%;
    padding: 30px;
  }
}

@media (max-width: 768px) {
  .login-container {
    padding: 20px;
  }

  .login-box {
    width: 100%;
    padding: 24px;
  }

  .title {
    font-size: 20px;
  }

  .logo {
    width: 40px;
    height: 40px;
  }
}
</style>
