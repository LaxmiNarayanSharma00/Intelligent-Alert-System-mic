// File: frontend/src/pages/ConfigPage.jsx

import React, { useState, useEffect } from "react";
import { getRuleConfig } from "../services/dashboardService";
import {
  Typography,
  Paper,
  CircularProgress,
  Alert,
  Box,
} from "@mui/material";

function ConfigPage() {
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchConfig = async () => {
      try {
        setLoading(true);
        const configData = await getRuleConfig();
        setConfig(configData);
        setError(null);
      } catch (err) {
        setError("Failed to fetch rule configuration.");
      } finally {
        setLoading(false);
      }
    };
    fetchConfig();
  }, []);

  let content;
  if (loading) {
    content = (
      <Box sx={{ display: "flex", justifyContent: "center", mt: 10 }}>
        <CircularProgress />
      </Box>
    );
  } else if (error) {
    content = <Alert severity="error">{error}</Alert>;
  } else if (config) {
    content = (
      <Paper component="pre" sx={{ p: 2, overflow: "auto" }}>
        {JSON.stringify(config, null, 2)}
      </Paper>
    );
  }

  return (
    <Box>
      <Typography variant="h5" gutterBottom>
        Active Rule Configuration
      </Typography>
      <Typography variant="body2" color="text.secondary" gutterBottom>
        This is the configuration loaded into the Rule Engine from
        data/rules.json on the server.
      </Typography>
      {content}
    </Box>
  );
}

export default ConfigPage;