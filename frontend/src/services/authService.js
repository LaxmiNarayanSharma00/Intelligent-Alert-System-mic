// File: frontend/src/services/authService.js

import axios from "axios";

// Create an Axios instance to talk to our backend
// (running on port 8000, as defined in docker-compose)
const api = axios.create({
  baseURL: "http://localhost:8000",
});

/**
 * Logs in a user.
 * @param {string} username
 * @param {string} password
 * @returns {Promise<object>} The response data, including the access_token
 */
export const login = async (username, password) => {
  // Your /token endpoint expects 'x-www-form-urlencoded' data
  const params = new URLSearchParams();
  params.append("username", username);
  params.append("password", password);

  try {
    const response = await api.post("/api/v1/token", params, {
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
    });
    
    // If login is successful, set the token for all future requests
    if (response.data.access_token) {
      setAuthToken(response.data.access_token);
    }
    return response.data;
  } catch (err) {
    console.error("Login failed:", err);
    // Clear token if login fails
    setAuthToken(null);
    throw err;
  }
};

/**
 * Sets the auth token on the default Axios header.
 * @param {string | null} token
 */
export const setAuthToken = (token) => {
  if (token) {
    // Apply the token to every request
    api.defaults.headers.common["Authorization"] = `Bearer ${token}`;
  } else {
    // Delete the token
    delete api.defaults.headers.common["Authorization"];
  }
};

// We will add more API calls here later (e.g., getAlerts)
export default api;