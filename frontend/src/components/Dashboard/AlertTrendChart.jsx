import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { Paper, Typography } from "@mui/material";

function AlertTrendChart({ data }) {
  return (
    <Paper sx={{ p: 2, mt: 3, height: 400 }}>
      <Typography variant="h6" gutterBottom>
        Alerts Over Time (Last 30 Days)
      </Typography>
      <ResponsiveContainer width="100%" height="90%">
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis allowDecimals={false} />
          <Tooltip />
          <Legend />
          
          {/* --- ADD ALL THREE LINES --- */}
          <Line
            type="monotone"
            dataKey="created"
            name="New Alerts"
            stroke="#8884d8"
            activeDot={{ r: 8 }}
          />
          <Line
            type="monotone"
            dataKey="escalated"
            name="Escalations"
            stroke="#d9534f" // Red
            activeDot={{ r: 8 }}
          />
          <Line
            type="monotone"
            dataKey="auto_closed"
            name="Auto-Closures"
            stroke="#5cb85c" // Green
            activeDot={{ r: 8 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </Paper>
  );
}

export default AlertTrendChart;