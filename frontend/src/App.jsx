// File: frontend/src/App.jsx

import React from "react";
import { Routes, Route,Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import AlertsPage from "./pages/AlertsPage";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import ConfigPage from "./pages/ConfigPage";
function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      
      {/* All protected routes go inside this element */}
      <Route
        path="/*"
        element={
          <ProtectedRoute>
            <Layout>
              {/* Nested routes appear inside the Layout's 'children' */}
              <Routes>
                <Route path="dashboard" element={<Dashboard />} />
                <Route path="alerts" element={<AlertsPage />} />
                {/* Add other protected pages here, e.g.: */}
                {/* <Route path="alerts" element={<AlertsPage />} /> */}
                <Route path="/" element={<Navigate to="/dashboard" replace />} />
              </Routes>
            </Layout>

            <Layout>
              <Routes>
                <Route path="dashboard" element={<Dashboard />} />
                <Route path="alerts" element={<AlertsPage />} />
                {/* --- ADD THIS NEW ROUTE --- */}
                <Route path="rules" element={<ConfigPage />} />
                {/* ---------------------------- */}
                <Route path="/" element={<Navigate to="/dashboard" replace />} />
              </Routes>
            </Layout>
            
          </ProtectedRoute>
        }
      />
    </Routes>
  );
}

export default App;