// File: frontend/src/pages/Dashboard.jsx (Modified)

import React, { useState, useEffect } from "react";
import {getDashboardData,
  getDashboardTrends } from "../services/dashboardService";
import AlertTrendChart from "../components/Dashboard/AlertTrendChart";  
import {
  Typography,
  Grid,
  CircularProgress,
  Alert,
  Box,
} from "@mui/material";
import SeveritySummary from "../components/Dashboard/SeveritySummary";
import TopOffenders from "../components/Dashboard/TopOffenders";
import RecentAutoClosed from "../components/Dashboard/RecentAutoClosed";

function Dashboard() {
  const [data, setData] = useState(null);
  const [trendData, setTrendData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    // Fetch data when the component mounts
    const fetchData = async () => {
      try {
        setLoading(true);
        const [summary, trends] = await Promise.all([
          getDashboardData(),
          getDashboardTrends(),
        ]);
        setData(summary);
        setTrendData(trends);
        setError(null);
      } catch (err) {
        setError("Failed to fetch dashboard data. The API might be down.");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", mt: 10 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (error) {
    return <Alert severity="error">{error}</Alert>;
  }

  if (!data) {
    return <Typography>No dashboard data available.</Typography>;
  }

  // If data is loaded, render the components
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard Summary
      </Typography>

      {/* 1. Severity Summary Cards */}
      <Box sx={{ mb: 4 }}>
        <SeveritySummary summary={data.severity_summary} />
      </Box>
      
      <Box sx={{ mb: 4 }}>
        <AlertTrendChart data={trendData} />
      </Box>

      {/* 2. Tables */}
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          {/* Top Offenders Table */}
          <TopOffenders offenders={data.top_offenders} />
        </Grid>
        <Grid item xs={12} md={6}>
          {/* Auto-Closed Table */}
          <RecentAutoClosed alerts={data.recent_auto_closed} />
        </Grid>
      </Grid>
    </Box>
  );
}

export default Dashboard;