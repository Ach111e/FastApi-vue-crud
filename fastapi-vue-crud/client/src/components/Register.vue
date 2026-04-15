<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8">
      <div>
        <h2 class="mt-6 text-center text-3xl font-extrabold text-gray-900">
          创建新账户
        </h2>
        <p class="mt-2 text-center text-sm text-gray-600">
          或者
          <a href="#" class="font-medium text-green-600 hover:text-green-500" v-on:click="switchToLogin">
            登录已有账户
          </a>
        </p>
      </div>
      <form class="mt-8 space-y-6" v-on:submit.prevent="handleRegister">
        <div v-if="error" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          {{ error }}
        </div>
        <div v-if="success" class="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded">
          注册成功！正在跳转到登录页面...
        </div>
        <div class="rounded-md shadow-sm -space-y-px">
          <div>
            <label for="username" class="sr-only">用户名</label>
            <input
              id="username"
              name="username"
              type="text"
              required
              class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-t-md focus:outline-none focus:ring-green-500 focus:border-green-500 focus:z-10 sm:text-sm"
              placeholder="用户名"
              v-model="username"
            />
          </div>
          <div>
            <label for="email" class="sr-only">邮箱</label>
            <input
              id="email"
              name="email"
              type="email"
              class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-green-500 focus:border-green-500 focus:z-10 sm:text-sm"
              placeholder="邮箱 (可选)"
              v-model="email"
            />
          </div>
          <div>
            <label for="fullName" class="sr-only">姓名</label>
            <input
              id="fullName"
              name="fullName"
              type="text"
              class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-green-500 focus:border-green-500 focus:z-10 sm:text-sm"
              placeholder="姓名 (可选)"
              v-model="fullName"
            />
          </div>
          <div>
            <label for="password" class="sr-only">密码</label>
            <input
              id="password"
              name="password"
              type="password"
              required
              class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-green-500 focus:border-green-500 focus:z-10 sm:text-sm"
              placeholder="密码"
              v-model="password"
            />
          </div>
          <div>
            <label for="confirmPassword" class="sr-only">确认密码</label>
            <input
              id="confirmPassword"
              name="confirmPassword"
              type="password"
              required
              class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-b-md focus:outline-none focus:ring-green-500 focus:border-green-500 focus:z-10 sm:text-sm"
              placeholder="确认密码"
              v-model="confirmPassword"
            />
          </div>
        </div>

        <div>
          <button
            type="submit"
            :disabled="loading || success"
            class="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500"
          >
            <span v-if="loading">注册中...</span>
            <span v-else>注册</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import AuthService from "../services/AuthService";

export default {
  name: "Register",
  data() {
    return {
      username: "",
      email: "",
      fullName: "",
      password: "",
      confirmPassword: "",
      error: "",
      success: false,
      loading: false
    };
  },
  methods: {
    getErrorDetail(error) {
      if (error.response && error.response.data && error.response.data.detail) {
        return error.response.data.detail;
      }
      return "注册失败，请稍后重试";
    },
    handleRegister() {
      var self = this;
      this.error = "";
      
      if (this.password !== this.confirmPassword) {
        this.error = "两次输入的密码不一致";
        return;
      }
      
      if (this.password.length < 6) {
        this.error = "密码长度至少为6位";
        return;
      }
      
      this.loading = true;
      
      AuthService.register(this.username, this.password, this.email, this.fullName)
        .then(function() {
          self.success = true;
          self.loading = false;
          setTimeout(function() {
            self.$router.push("/login");
          }, 2000);
        })
        .catch(function(error) {
          self.error = self.getErrorDetail(error);
          self.loading = false;
        });
    },
    switchToLogin() {
      this.$router.push("/login");
    }
  }
};
</script>
