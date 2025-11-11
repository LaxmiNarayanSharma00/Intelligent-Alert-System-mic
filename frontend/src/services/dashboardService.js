// File: frontend/src/services/dashboardService.js

// We import the default axios instance from authService,
// which already has the base URL and auth token configured.
import api from "./authService";

/**
 * Fetches the main dashboard summary data.
 * @returns {Promise<object>} The dashboard data.
 */
export const getDashboardData = async () => {
  try {
    const response = await api.get("/api/v1/dashboard/summary");
    return response.data;
  } catch (err) {
    console.error("Failed to fetch dashboard data:", err);
    throw err;
  }
};

/**
 * Fetches the alert trend data.
 * @returns {Promise<Array>} A list of {date, count} objects.
 */
export const getDashboardTrends = async () => {
  try {
    const response = await api.get("/api/v1/dashboard/trends");
    return response.data;
  } catch (err) {
    console.error("Failed to fetch dashboard trends:", err);
    throw err;
  }
};

/**
 * Fetches the currently loaded rule configuration.
 * @returns {Promise<object>} The rule config object.
 */
export const getRuleConfig = async () => {
  try {
    const response = await api.get("/api/v1/dashboard/rules");
    return response.data;
  } catch (err) {
    console.error("Failed to fetch rule config:", err);
    throw err;
  }
};