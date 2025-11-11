// File: frontend/src/components/Alerts/AlertDrillDownModal.jsx

import React, { useState } from "react";
import {
  Modal,
  Box,
  Typography,
  Button,
  Paper,
  Grid,
  List,
  ListItem,
  ListItemText,
  Divider,
  Alert,
} from "@mui/material";
import { resolveAlert } from "../../services/alertService";

// Modal styling
const style = {
  position: "absolute",
  top: "50%",
  left: "50%",
  transform: "translate(-50%, -50%)",
  width: 800,
  bgcolor: "background.paper",
  boxShadow: 24,
  p: 4,
};

const formatTimestamp = (isoString) =>
  isoString ? new Date(isoString).toLocaleString() : "N/A";

function AlertDrillDownModal({ alert, open, onClose }) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [currentAlert, setCurrentAlert] = useState(alert);

  const isResolvable =
    currentAlert.status === "OPEN" || currentAlert.status === "ESCALATED";

  const handleResolve = async () => {
    setLoading(true);
    setError(null);
    try {
      const updatedAlert = await resolveAlert(currentAlert.id);
      setCurrentAlert(updatedAlert); // Update state to show new status
    } catch (err) {
      setError("Failed to resolve alert.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal open={open} onClose={onClose}>
      <Box sx={style}>
        <Typography variant="h5" gutterBottom>
          Alert Details ({currentAlert.alert_id})
        </Typography>
        <Grid container spacing={2}>
          {/* Left Side: History */}
          <Grid item xs={6}>
            <Typography variant="h6">History</Typography>
            <Paper variant="outlined" sx={{ maxHeight: 300, overflow: "auto" }}>
              <List dense>
                {currentAlert.history
                  .slice()
                  .reverse()
                  .map((entry, index) => (
                    <React.Fragment key={index}>
                      <ListItem>
                        <ListItemText
                          primary={
                            <strong>{entry.status}</strong>
                          }
                          secondary={
                            <>
                              {formatTimestamp(entry.timestamp)}
                              <br />
                              {entry.details}
                            </>
                          }
                        />
                      </ListItem>
                      <Divider />
                    </React.Fragment>
                  ))}
              </List>
            </Paper>
          </Grid>

          {/* Right Side: Metadata */}
          <Grid item xs={6}>
            <Typography variant="h6">Event Data (Metadata)</Typography>
            <Paper variant="outlined" sx={{ p: 2, maxHeight: 300, overflow: "auto" }}>
              <pre>{JSON.stringify(currentAlert.event_data, null, 2)}</pre>
            </Paper>
          </Grid>
        </Grid>

        {error && (
          <Alert severity="error" sx={{ mt: 2 }}>
            {error}
          </Alert>
        )}

        <Box sx={{ mt: 3, display: "flex", justifyContent: "flex-end" }}>
          <Button onClick={onClose} sx={{ mr: 1 }}>
            Close
          </Button>
          <Button
            variant="contained"
            color="primary"
            onClick={handleResolve}
            disabled={!isResolvable || loading}
          >
            {loading ? "Resolving..." : "Manually Resolve"}
          </Button>
        </Box>
      </Box>
    </Modal>
  );
}

export default AlertDrillDownModal;