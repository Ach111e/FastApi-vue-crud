import axios from "axios";

const API_URL = process.env.VUE_APP_BACKEND_API;

class AuthService {
  login(username, password) {
    const formData = new FormData();
    formData.append("username", username);
    formData.append("password", password);
    
    return axios
      .post(`${API_URL}/token`, formData)
      .then(response => {
        if (response.data.access_token) {
          localStorage.setItem("user", JSON.stringify(response.data));
        }
        return response.data;
      });
  }

  logout() {
    localStorage.removeItem("user");
  }

  register(username, password, email, fullName) {
    return axios.post(`${API_URL}/register`, {
      username,
      password,
      email,
      full_name: fullName
    });
  }

  getCurrentUser() {
    return JSON.parse(localStorage.getItem("user"));
  }

  isAuthenticated() {
    const user = this.getCurrentUser();
    return user && user.access_token;
  }

  getAuthHeader() {
    const user = this.getCurrentUser();
    if (user && user.access_token) {
      return { Authorization: "Bearer " + user.access_token };
    } else {
      return {};
    }
  }

  isAdmin() {
    const user = this.getCurrentUser();
    return user && user.user && user.user.role === "admin";
  }

  isUser() {
    const user = this.getCurrentUser();
    return user && user.user && (user.user.role === "admin" || user.user.role === "user");
  }
}

export default new AuthService();
