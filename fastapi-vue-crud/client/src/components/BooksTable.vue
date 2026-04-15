<template>
  <div class="py-6">
    <h1 class="text-4xl tracking-wide text-gray-800 border-b mb-4">
      {{ heading }}
    </h1>

    <div v-if="!isAuthenticated" class="bg-yellow-100 border border-yellow-400 text-yellow-700 px-4 py-3 rounded mb-4">
      请先 <router-link to="/login" class="text-blue-600 hover:underline">登录</router-link> 以访问书籍管理功能。
    </div>

    <div v-else-if="error" class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
      {{ error }}
      <button v-if="error.indexOf('401') !== -1 || error.indexOf('403') !== -1" class="ml-2 text-blue-600 hover:underline" v-on:click="handleAuthError">
        请重新登录
      </button>
    </div>

    <div v-if="isAuthenticated">
      <div>
        <button
          v-if="canEdit"
          type="button"
          class="bg-green-500 hover:bg-green-700 text-white px-4 py-2 mb-4 rounded"
          v-on:click="openModal('add')"
        >
          添加书籍
        </button>
      </div>

      <table class="table-fixed">
        <thead>
          <tr>
            <th class="px-4 py-2">书名</th>
            <th class="px-4 py-2">作者</th>
            <th class="px-4 py-2">已读</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <template v-for="(book, index) in books">
            <tr v-bind:key="book.title + '-row'" class="even:bg-gray-200">
              <td v-bind:key="book.title + '-title'" class="border px-4 py-2">
                {{ book.title }}
              </td>
              <td v-bind:key="book.title + '-author'" class="border px-4 py-2">
                {{ book.author }}
              </td>
              <td v-bind:key="book.title + '-read'" class="border px-4 py-2">
                {{ book.read ? "是" : "否" }}
              </td>
              <td class="border px-4 py-2">
                <div role="group">
                  <button
                    v-if="canEdit"
                    type="button"
                    class="bg-blue-500 hover:bg-blue-700 rounded text-white text-sm px-3 py-2 mr-3"
                    v-on:click="openModal('edit', index)"
                  >
                    更新
                  </button>
                  <button
                    v-if="canDelete"
                    type="button"
                    class="bg-red-500 hover:bg-red-700 rounded text-white text-sm px-3 py-2"
                    v-on:click="openModal('delete', index)"
                  >
                    删除
                  </button>
                </div>
              </td>
            </tr>
          </template>
        </tbody>
      </table>

      <Modal v-if="showModal" v-on:closeModal="onCloseModal" v-bind="modalState">
      </Modal>
    </div>
  </div>
</template>

<script>
import axios from "axios";
import Modal from "./Modal.vue";
import AuthService from "../services/AuthService";

const modalStates = {
  NORMAL: {},
  ADD: {
    heading: "添加书籍",
    buttonText: "添加",
    buttonColor: "green",
    showForm: true
  },
  EDIT: {
    heading: "更新书籍信息",
    buttonText: "更新",
    buttonColor: "blue",
    showForm: true
  },
  DELETE: {
    heading: "确定要删除这本书吗？",
    buttonText: "删除",
    buttonColor: "red",
    showForm: false
  }
};

export default {
  name: "BooksTable",
  components: {
    Modal
  },
  props: {
    heading: String
  },
  data() {
    return {
      books: [],
      showModal: false,
      modalState: {},
      rowEdited: -1,
      error: ""
    };
  },
  computed: {
    isAuthenticated() {
      return AuthService.isAuthenticated();
    },
    canEdit() {
      return AuthService.isUser();
    },
    canDelete() {
      return AuthService.isAdmin();
    }
  },
  methods: {
    openModal(m, index) {
      if (index === undefined) {
        index = -1;
      }
      this.rowEdited = index;
      switch (m) {
        case "add":
          this.modalState = modalStates.ADD;
          break;
        case "edit":
          this.modalState = modalStates.EDIT;
          break;
        case "delete":
          this.modalState = modalStates.DELETE;
          break;
        default:
          throw new TypeError(
            "State was " + m + " which is not add, edit or delete"
          );
      }
      this.showModal = true;
    },
    onCloseModal(modalPayload) {
      var currentState = this.modalState;
      var editedId = this.rowEdited;
      this.modalState = modalStates.NORMAL;
      this.rowEdited = -1;
      this.showModal = false;
      if (
        Object.keys(modalPayload).length === 0 &&
        modalPayload.constructor === Object
      ) {
        return;
      }
      switch (currentState) {
        case modalStates.ADD:
          this.addBook(modalPayload);
          break;
        case modalStates.EDIT:
          this.editBook(modalPayload, editedId);
          break;
        case modalStates.DELETE:
          this.removeBook(editedId);
      }
    },
    getAuthConfig() {
      return {
        headers: AuthService.getAuthHeader()
      };
    },
    handleAuthError() {
      AuthService.logout();
      this.$router.push("/login");
    },
    getErrorDetail(error) {
      if (error.response && error.response.data && error.response.data.detail) {
        return error.response.data.detail;
      }
      return error.message;
    },
    getBooks() {
      if (!this.isAuthenticated) {
        return;
      }
      
      this.error = "";
      var path = process.env.VUE_APP_BACKEND_API + "/books";
      var self = this;
      axios
        .get(path, this.getAuthConfig())
        .then(function(res) {
          self.books = res.data.data;
        })
        .catch(function(error) {
          console.error(error);
          if (error.response && error.response.status === 401) {
            self.error = "登录已过期，请重新登录 (401)";
          } else if (error.response && error.response.status === 403) {
            self.error = "权限不足 (403)";
          } else {
            self.error = "获取书籍列表失败: " + self.getErrorDetail(error);
          }
        });
    },
    addBook(payload) {
      var path = process.env.VUE_APP_BACKEND_API + "/books";
      var self = this;
      axios
        .post(path, payload, this.getAuthConfig())
        .then(function() {
          self.getBooks();
        })
        .catch(function(error) {
          console.log(error);
          if (error.response && error.response.status === 401) {
            self.error = "登录已过期，请重新登录 (401)";
          } else if (error.response && error.response.status === 403) {
            self.error = "权限不足，无法添加书籍 (403)";
          } else {
            self.error = "添加书籍失败: " + self.getErrorDetail(error);
          }
          self.getBooks();
        });
    },
    editBook(payload, id) {
      var path = process.env.VUE_APP_BACKEND_API + "/books/" + id;
      var self = this;
      axios
        .put(path, payload, this.getAuthConfig())
        .then(function() {
          self.getBooks();
        })
        .catch(function(error) {
          console.log(error);
          if (error.response && error.response.status === 401) {
            self.error = "登录已过期，请重新登录 (401)";
          } else if (error.response && error.response.status === 403) {
            self.error = "权限不足，无法编辑书籍 (403)";
          } else {
            self.error = "编辑书籍失败: " + self.getErrorDetail(error);
          }
          self.getBooks();
        });
    },
    removeBook(id) {
      var path = process.env.VUE_APP_BACKEND_API + "/books/" + id;
      var self = this;
      axios
        .delete(path, this.getAuthConfig())
        .then(function() {
          self.getBooks();
        })
        .catch(function(error) {
          console.log(error);
          if (error.response && error.response.status === 401) {
            self.error = "登录已过期，请重新登录 (401)";
          } else if (error.response && error.response.status === 403) {
            self.error = "权限不足，只有管理员可以删除书籍 (403)";
          } else {
            self.error = "删除书籍失败: " + self.getErrorDetail(error);
          }
          self.getBooks();
        });
    }
  },
  mounted() {
    if (this.isAuthenticated) {
      this.getBooks();
    }
  },
  watch: {
    isAuthenticated: function(newVal) {
      if (newVal) {
        this.getBooks();
      }
    }
  }
};
</script>
