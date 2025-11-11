// File: frontend/src/components/Dashboard/SeveritySummary.jsx

import React from "react";
import { Grid, Card, CardContent, Typography } from "@mui/material";

// Helper component for each card
const SummaryCard = ({ title, value, color = "text.primary" }) => (
  <Grid item xs={12} sm={6} md={3}>
    <Card>
      <CardContent>
        <Typography sx={{ fontSize: 14 }} color="text.secondary" gutterBottom>
          {title}
        </Typography>
        <Typography variant="h4" component="div" sx={{ color: color }}>
          {value}
        </Typography>
      </CardContent>
    </Card>
  </Grid>
);

function SeveritySummary({ summary }) {
  return (
    <Grid container spacing={3}>
      <SummaryCard 
        title="Escalated" 
        value={summary.ESCALATED} 
        color="error.main" // Make it red
      />
      <SummaryCard 
        title="Open" 
        value={summary.OPEN} 
      />
      {/* You can add the other summary fields here if you like */}
    </Grid>
  );
}

export default SeveritySummary;