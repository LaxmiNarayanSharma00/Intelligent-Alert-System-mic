// File: frontend/src/components/ProtectedRoute.jsx

import React from "react";
import { useAuth } from "../context/AuthContext";
import { Navigate, useLocation } from "react-router-dom";
import { Box, CircularProgress } from "@mui/material";

function ProtectedRoute({ children }) {
  const { isAuthenticated , isLoading} = useAuth();
  const location = useLocation();
  if (isLoading) {
    // While context is loading, show a full-screen spinner
    // This PREVENTS the 'children' (Dashboard) from loading
    return (
      <Box
        sx={{
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          height: "100vh",
        }}
      >
        <CircularProgress />
      </Box>
    );
  }
  
  if (!isAuthenticated) {
    // Redirect them to the /login page, but save the location they were
    // trying to go to so we can send them there after they login.
    return <Navigate to="/login" state={{ from: location }} replace />;
  }

  return children;
}

export default ProtectedRoute;