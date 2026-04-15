<template>
  <div class="flex justify-between items-center py-4 bg-green-500">
    <div class="flex-shrink-0 ml-10 cursor-default">
      <span class="ml-1 text-3xl text-white font-semibold">书籍管理系统</span>
    </div>
    <ul class="hidden md:flex overflow-x-hidden mr-10 font-semibold items-center">
      <li class="mr-6 p-1 border-b-2 border-orange-500">
        <a class="text-white cursor-default" href="#">首页</a>
      </li>
      <li v-if="isAuthenticated" class="mr-6 p-1">
        <span class="text-white">
          欢迎, {{ getUsername() }}
          <span v-if="isAdmin" class="ml-2 px-2 py-1 bg-orange-500 rounded text-xs">管理员</span>
          <span v-else class="ml-2 px-2 py-1 bg-blue-500 rounded text-xs">普通用户</span>
        </span>
      </li>
      <li v-if="!isAuthenticated" class="mr-6 p-1">
        <router-link to="/login" class="text-white hover:text-green-300">登录</router-link>
      </li>
      <li v-if="!isAuthenticated" class="mr-6 p-1">
        <router-link to="/register" class="text-white hover:text-green-300">注册</router-link>
      </li>
      <li v-if="isAuthenticated" class="mr-6 p-1">
        <button 
          class="text-white hover:text-green-300 bg-transparent border-none cursor-pointer"
          v-on:click="handleLogout"
        >
          登出
        </button>
      </li>
    </ul>
  </div>
</template>

<script>
import AuthService from "../services/AuthService";

export default {
  name: "Header",
  computed: {
    isAuthenticated() {
      return AuthService.isAuthenticated();
    },
    currentUser() {
      return AuthService.getCurrentUser();
    },
    isAdmin() {
      return AuthService.isAdmin();
    }
  },
  methods: {
    getUsername() {
      var user = this.currentUser;
      if (user && user.user && user.user.username) {
        return user.user.username;
      }
      return "用户";
    },
    handleLogout() {
      AuthService.logout();
      this.$router.push("/login");
    }
  }
};
</script>
