// File: frontend/src/pages/AlertsPage.jsx

import React, { useState, useEffect } from "react";
import { Box, Typography, Paper, Alert, ButtonGroup, Button } from "@mui/material";
import { DataGrid, GridToolbar } from "@mui/x-data-grid";
import { getAlerts, resolveAlert } from "../services/alertService";
import AlertDrillDownModal from "../components/Alerts/AlertDrillDownModal";

const formatTimestamp = (isoString) =>
  isoString ? new Date(isoString).toLocaleString() : "N/A";

function AlertsPage() {
  const [paginationModel, setPaginationModel] = useState({
    page: 0,
    pageSize: 25,
  });
  const [dateFilter, setDateFilter] = useState("all");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [rows, setRows] = useState([]);
  const [rowCount, setRowCount] = useState(0);

  // Drill-down modal state
  const [modalOpen, setModalOpen] = useState(false);
  const [selectedAlert, setSelectedAlert] = useState(null);

  // Columns definition for the DataGrid
  const columns = [
    { field: "id", headerName: "DB ID", width: 90 },
    { field: "alert_id", headerName: "Alert ID", width: 250 },
    {
      field: "status",
      headerName: "Status",
      width: 120,
      cellClassName: (params) => `status-${params.value?.toLowerCase()}`,
    },
    { field: "source_type", headerName: "Source Type", width: 150 },
    { field: "severity", headerName: "Severity", width: 100 },
    {
      field: "timestamp",
      headerName: "Event Time",
      width: 200,
      valueFormatter: (params) => formatTimestamp(params.value),
    },
    {
      field: "actions",
      headerName: "Actions",
      width: 120,
      renderCell: (params) => (
        <button
          onClick={() => handleDrillDown(params.row)}
          style={{ cursor: "pointer" }}
        >
          View
        </button>
      ),
    },
  ];

  // Fetch data when pagination changes
  useEffect(() => {
    const fetchAlerts = async () => {
      setLoading(true);
      setError(null);
      try {
        const params = {
          skip: paginationModel.page * paginationModel.pageSize,
          limit: paginationModel.pageSize,
        };
        if (dateFilter === "24h") {
          params.start_date = new Date(
            Date.now() - 24 * 60 * 60 * 1000
          ).toISOString();
        } else if (dateFilter === "7d") {
          params.start_date = new Date(
            Date.now() - 7 * 24 * 60 * 60 * 1000
          ).toISOString();
        }

        const data = await getAlerts(params);
        setRows(data.alerts);
        setRowCount(data.total);
      } catch (err) {
        setError("Failed to fetch alerts.");
      } finally {
        setLoading(false);
      }
    };
    fetchAlerts();
  }, [paginationModel, dateFilter]);

  useEffect(() => {
    setPaginationModel((prev) => ({ ...prev, page: 0 }));
  }, [dateFilter]);

  const handleDrillDown = (alert) => {
    setSelectedAlert(alert);
    setModalOpen(true);
  };

  const handleCloseModal = () => {
    setModalOpen(false);
    setSelectedAlert(null);
    // Refresh data in case status changed
    setPaginationModel({ ...paginationModel });
  };


  // Add some basic styling for status colors
  return (
    <Paper sx={{ height: 700, width: "100%", p: 2 }}>
      <style>
        {`
          .status-open { background-color: #e0e0e0; }
          .status-escalated { background-color: #ffcdd2; font-weight: bold; }
          .status-auto_closed { background-color: #c8e6c9; }
          .status-resolved { background-color: #bbdefb; }
        `}
      </style>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h5">
          Alert Management
        </Typography>

        {/* --- ADD THIS BUTTON GROUP --- */}
        <ButtonGroup variant="outlined" size="small">
          <Button
            variant={dateFilter === "all" ? "contained" : "outlined"}
            onClick={() => setDateFilter("all")}
          >
            All Time
          </Button>
          <Button
            variant={dateFilter === "7d" ? "contained" : "outlined"}
            onClick={() => setDateFilter("7d")}
          >
            Last 7 Days
          </Button>
          <Button
            variant={dateFilter === "24h" ? "contained" : "outlined"}
            onClick={() => setDateFilter("24h")}
          >
            Last 24 Hours
          </Button>
        </ButtonGroup>
      </Box>

      {error && <Alert severity="error">{error}</Alert>}
      <DataGrid
        rows={rows}
        columns={columns}
        rowCount={rowCount}
        loading={loading}
        pageSizeOptions={[25, 50, 100]}
        paginationModel={paginationModel}
        paginationMode="server"
        onPaginationModelChange={setPaginationModel}
        slots={{ toolbar: GridToolbar }} // Enable filtering, export, etc.
      />
      {selectedAlert && (
        <AlertDrillDownModal
          alert={selectedAlert}
          open={modalOpen}
          onClose={handleCloseModal}
        />
      )}
    </Paper>
  );
}

export default AlertsPage;