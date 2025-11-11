// File: frontend/src/components/Dashboard/RecentAutoClosed.jsx

import React from "react";
import {
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
} from "@mui/material";

function RecentAutoClosed({ alerts }) {
  const formatTimestamp = (isoString) => {
    if (!isoString) return "N/A";
    return new Date(isoString).toLocaleString();
  };

  return (
    <Paper sx={{ p: 2, mt: 3 }}>
      <Typography variant="h6" gutterBottom>
        Recently Auto-Closed Alerts
      </Typography>
      <TableContainer>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Alert ID</TableCell>
              <TableCell>Source Type</TableCell>
              <TableCell>Closed At</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {alerts.map((alert) => (
              <TableRow key={alert.alert_id}>
                <TableCell>{alert.alert_id}</TableCell>
                <TableCell>{alert.source_type}</TableCell>
                {/* 'updated_at' is when the status changed to AUTO_CLOSED */}
                <TableCell>{formatTimestamp(alert.updated_at)}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
}

export default RecentAutoClosed;