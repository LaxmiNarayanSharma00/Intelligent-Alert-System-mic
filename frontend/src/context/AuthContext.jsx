// File: frontend/src/context/AuthContext.jsx

import React, { createContext, useContext, useState, useEffect } from "react";
import * as authService from "../services/authService";

// Create the context
const AuthContext = createContext();

// Create the provider component
export const AuthProvider = ({ children }) => {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [isAuthenticated, setIsAuthenticated] = useState(!!token);
  const [isLoading, setIsLoading] = useState(true);

  // Check for token in local storage on initial load
useEffect(() => {
    try {
      const storedToken = localStorage.getItem("token");
      if (storedToken) {
        setToken(storedToken);
        setIsAuthenticated(true);
        authService.setAuthToken(storedToken);
      }
    } catch (e) {
      // Handle potential errors reading localStorage
      console.error("Error loading auth token", e);
      setIsAuthenticated(false);
      setToken(null);
    } finally {
      // --- THIS IS THE KEY ---
      // Whether we found a token or not, we are done loading.
      setIsLoading(false);
    }
  }, []);

  const login = async (username, password) => {
    try {
      const data = await authService.login(username, password);
      localStorage.setItem("token", data.access_token);
      setToken(data.access_token);
      setIsAuthenticated(true);
    } catch (error) {
      // Handle login error (e.g., show a message)
      console.error("Login failed in context", error);
      throw error; // Re-throw to let the form handle it
    }
  };

  const logout = () => {
    localStorage.removeItem("token");
    setToken(null);
    setIsAuthenticated(false);
    authService.setAuthToken(null);
  };

  return (
    <AuthContext.Provider value={{ token, isAuthenticated, isLoading,login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

// Create a custom hook to use the context
export const useAuth = () => {
  return useContext(AuthContext);
};