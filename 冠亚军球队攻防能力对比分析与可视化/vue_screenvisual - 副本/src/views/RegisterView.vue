<script setup>
import {ref} from "vue";
import {useRouter} from 'vue-router'
import axios from "axios";
import {ElMessage} from "element-plus";

const router = useRouter()

const form = ref({
  name: '',
  email: '',
  password: ''
})
const api = 'http://localhost:8000/api/register/'
const register = async () => {
  const res = await axios.post(api, form.value).then(res => {
    localStorage.setItem('userKey', res.data.token)
    ElMessage.success('注册成功，即将跳转登录页面')
    router.push('/login')
  }).catch(err => {
    const errorMsg = err.response?.data?.name || '注册失败'
    ElMessage.error(errorMsg)
  })
}
const login = () => {
  router.push('/login')
}
</script>

<template>
  <div class="register-container">
    <div class="background-decoration"></div>
    <el-card class="register-card" shadow="hover">
      <h1 class="title">注册账号</h1>
      <el-form :model="form" ref="formRef" label-width="80px">
        <el-form-item label="用户名" prop="name"
                      :rules="[{ required: true, message: '请输入用户名', trigger: 'blur' }]">
          <el-input v-model="form.name" placeholder="请输入用户名">
            <template #prefix>
              <i class="el-icon-user"></i>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item label="密码" prop="password"
                      :rules="[{ required: true, message: '请输入密码', trigger: 'blur' }]">
          <el-input v-model="form.password" type="password" placeholder="请输入密码">
            <template #prefix>
              <i class="el-icon-lock"></i>
            </template>
          </el-input>
        </el-form-item>
         <el-form-item label="邮箱" prop="email"
                        :rules="[{ required: true, message: '请输入邮箱', trigger: 'blur' }]">
          <el-input v-model="form.email" placeholder="请输入邮箱">
            <template #prefix>
              <i class="el-icon-message"></i>
            </template>
          </el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="register" class="submit-button">立即注册</el-button>
          <div class="login-link">
            已有账号？<a @click="login" class="link-button">登录</a>
          </div>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<style scoped lang="scss">
// 定义颜色变量
$primary-color: #3b82f6;
$primary-hover: #2563eb;
$secondary-color: #10b981;
$background-color: #f3f4f6;
$card-background: #ffffff;
$text-primary: #1f2937;
$text-secondary: #6b7280;
$box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);

.register-container {
  width: 100%;
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #f0f9ff 0%, #e6f7ff 100%);
  position: relative;
  overflow: hidden;
  box-sizing: border-box;

  .background-decoration {
    position: absolute;
    width: 1000px;
    height: 1000px;
    border-radius: 50%;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(37, 99, 235, 0.1) 100%);
    top: -400px;
    right: -300px;
    z-index: 0;

    &::after {
      content: "";
      position: absolute;
      width: 700px;
      height: 700px;
      border-radius: 50%;
      background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.1) 100%);
      bottom: -200px;
      left: -300px;
    }
  }

  .register-card {
    width: 450px;
    padding: 40px;
    border-radius: 16px;
    background-color: $card-background;
    box-shadow: $box-shadow;
    position: relative;
    z-index: 1;
    border: none;
    animation: fadeIn 0.6s ease-in-out;

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(20px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .title {
      font-size: 28px;
      color: $text-primary;
      text-align: center;
      margin-bottom: 30px;
      font-weight: 600;
      position: relative;

      &::after {
        content: "";
        display: block;
        width: 60px;
        height: 4px;
        background: linear-gradient(to right, $primary-color, $secondary-color);
        margin: 12px auto 0;
        border-radius: 4px;
      }
    }

    :deep(.el-form-item) {
      margin-bottom: 25px;

      .el-form-item__label {
        color: $text-secondary;
        font-weight: 500;
        padding-right: 8px;
      }

      .el-input {
        --el-input-height: 48px;

        &__wrapper {
          border-radius: 8px;
          box-shadow: 0 0 0 1px rgba(0, 0, 0, 0.1);
          transition: all 0.3s;
          padding: 0 15px;

          &:hover {
            box-shadow: 0 0 0 1px rgba($primary-color, 0.4);
          }

          &.is-focus {
            box-shadow: 0 0 0 2px rgba($primary-color, 0.2);
          }
        }

        &__inner {
          height: 48px;
          font-size: 15px;
          color: $text-primary;

          &::placeholder {
            color: lighten($text-secondary, 15%);
          }
        }

        .el-input__prefix {
          color: $text-secondary;
          font-size: 18px;
        }
      }

      &.is-error {
        .el-input__wrapper {
          box-shadow: 0 0 0 1px #f87171;
        }
      }
    }

    .submit-button {
      width: 100%;
      margin-top: 10px;
      height: 48px;
      font-size: 16px;
      font-weight: 500;
      background: linear-gradient(to right, $primary-color, $primary-hover);
      border: none;
      border-radius: 8px;
      transition: all 0.3s;

      &:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba($primary-color, 0.4);
      }

      &:active {
        transform: translateY(0);
      }
    }

    .login-link {
      margin-top: 20px;
      text-align: center;
      color: $text-secondary;
      font-size: 14px;

      .link-button {
        color: $primary-color;
        cursor: pointer;
        font-weight: 500;
        text-decoration: none;
        transition: all 0.2s;

        &:hover {
          color: $primary-hover;
          text-decoration: underline;
        }
      }
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .register-container {
    padding: 20px;
    background: linear-gradient(145deg, #f0f9ff 0%, #e6f7ff 100%);

    .register-card {
      width: 100%;
      max-width: 400px;
      padding: 30px 20px;
      margin: 0;

      .title {
        font-size: 24px;
        margin-bottom: 25px;
      }

      :deep(.el-form-item) {
        .el-form-item__label {
          padding-bottom: 8px;
        }
      }
    }
  }
}

@media (max-width: 480px) {
  .register-container {
    .register-card {
      padding: 25px 15px;

      .title {
        font-size: 22px;
      }

      :deep(.el-form-item) {
        margin-bottom: 20px;

        .el-input__wrapper {
          padding: 0 12px;
        }

        .el-input__inner {
          height: 44px;
        }
      }

      .submit-button {
        height: 44px;
      }
    }
  }
}
</style>
