<template>
  <div class="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
    <div class="max-w-md w-full space-y-8">
      <div>
        <h2 class="mt-6 text-center text-3xl font-extrabold text-gray-900">
          登录您的账户
        </h2>
        <p class="mt-2 text-center text-sm text-gray-600">
          或者
          <a href="#" class="font-medium text-green-600 hover:text-green-500" v-on:click="switchToRegister">
            注册一个新账户
          </a>
        </p>
      </div>
      <form class="mt-8 space-y-6" v-on:submit.prevent="handleLogin">
        <div v-if="error" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
          {{ error }}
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
            <label for="password" class="sr-only">密码</label>
            <input
              id="password"
              name="password"
              type="password"
              required
              class="appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-b-md focus:outline-none focus:ring-green-500 focus:border-green-500 focus:z-10 sm:text-sm"
              placeholder="密码"
              v-model="password"
            />
          </div>
        </div>

        <div class="flex items-center justify-between">
          <div class="text-sm">
            <p class="text-gray-600">
              测试账户: admin/admin123 或 user/user123
            </p>
          </div>
        </div>

        <div>
          <button
            type="submit"
            :disabled="loading"
            class="group relative w-full flex justify-center py-2 px-4 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-green-500"
          >
            <span v-if="loading">登录中...</span>
            <span v-else>登录</span>
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import AuthService from "../services/AuthService";

export default {
  name: "Login",
  data() {
    return {
      username: "",
      password: "",
      error: "",
      loading: false
    };
  },
  methods: {
    getErrorDetail(error) {
      if (error.response && error.response.data && error.response.data.detail) {
        return error.response.data.detail;
      }
      return "登录失败，请检查用户名和密码";
    },
    handleLogin() {
      var self = this;
      this.error = "";
      this.loading = true;
      
      AuthService.login(this.username, this.password)
        .then(function() {
          self.$emit("loginSuccess");
          self.$router.push("/");
        })
        .catch(function(error) {
          self.error = self.getErrorDetail(error);
          self.loading = false;
        });
    },
    switchToRegister() {
      this.$router.push("/register");
    }
  }
};
</script>
