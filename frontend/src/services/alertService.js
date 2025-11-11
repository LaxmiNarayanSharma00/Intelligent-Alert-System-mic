// File: frontend/src/services/alertService.js

import api from "./authService"; // Re-use the configured axios instance

/**
 * Fetches a paginated list of alerts.
 * @param {object} params - { skip, limit, status, source_type }
 * @returns {Promise<object>} { alerts: [], total: 0 }
 */
export const getAlerts = async (params) => {
  try {
    const response = await api.get("/api/v1/alerts", { params });
    return response.data;
  } catch (err) {
    console.error("Failed to fetch alerts:", err);
    throw err;
  }
};

/**
 * Manually resolves an alert.
 * @param {number} alertId - The internal integer ID of the alert
 * @returns {Promise<object>} The updated alert object
 */
export const resolveAlert = async (alertId) => {
  try {
    const response = await api.patch(`/api/v1/alerts/${alertId}/resolve`);
    return response.data;
  } catch (err) {
    console.error(`Failed to resolve alert ${alertId}:`, err);
    throw err;
  }
};