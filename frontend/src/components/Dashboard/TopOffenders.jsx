// File: frontend/src/components/Dashboard/TopOffenders.jsx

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

function TopOffenders({ offenders }) {
  return (
    <Paper sx={{ p: 2, mt: 3 }}>
      <Typography variant="h6" gutterBottom>
        Top 5 Offenders
      </Typography>
      <TableContainer>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Driver ID</TableCell>
              <TableCell align="right">Open/Escalated Alerts</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {offenders.map((offender) => (
              <TableRow key={offender.driver_id}>
                <TableCell>{offender.driver_id}</TableCell>
                <TableCell align="right">{offender.alert_count}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
}

export default TopOffenders;