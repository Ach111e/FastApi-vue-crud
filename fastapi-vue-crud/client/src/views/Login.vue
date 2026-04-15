<template>
  <div>
    <Header />
    <LoginComponent v-on:loginSuccess="handleLoginSuccess" />
  </div>
</template>

<script>
import Header from "../components/Header.vue";
import LoginComponent from "../components/Login.vue";

export default {
  name: "Login",
  components: {
    Header,
    LoginComponent
  },
  methods: {
    handleLoginSuccess() {
      const redirect = this.$route.query.redirect || "/";
      this.$router.push(redirect);
    }
  }
};
</script>
