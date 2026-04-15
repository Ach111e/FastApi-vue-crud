<template>
  <div>
    <Header />
    <RegisterComponent />
  </div>
</template>

<script>
import Header from "../components/Header.vue";
import RegisterComponent from "../components/Register.vue";

export default {
  name: "Register",
  components: {
    Header,
    RegisterComponent
  }
};
</script>
