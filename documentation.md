# Project Documentation

## Methodologies and Assumptions

This document outlines the methodologies and assumptions used in the UPI Analysis project.

### Data Processing

- **CPI Data**: Consumer Price Index (CPI) data is processed to calculate inflation rates and growth rates. Missing values are handled by filling with 0, assuming no change for the initial period in a series.
- **Growth Rate Calculation**: The growth rate is calculated as the percentage change between consecutive periods. For grouped data (e.g., by state), the percentage change is calculated within each group.
- **Rate of Change Calculation**: The rate of change is calculated as the percentage change over a specified period. Similar to growth rate, for grouped data, the calculation is performed within each group.

### Predictions

The `Predictor` class in `src/predictions.py` provides several methods for economic forecasting and suitability analysis:

- **Simple Linear Forecast**: Implements linear regression to project future values of economic indicators.
- **Moving Average Forecast**: Uses a simple moving average technique to forecast future trends.
- **Advanced Forecast (ARIMA)**: Leverages ARIMA (AutoRegressive Integrated Moving Average) models for more sophisticated time series forecasting. It includes a fallback mechanism to linear regression if ARIMA model fitting encounters issues.
- **Income vs. Cost of Living Analysis**: Analyzes the relationship between average income and the cost of living across different states, providing insights into economic affordability.
- **Future Suitability Analysis**: Evaluates the economic suitability of various states based on user-defined preferences (e.g., cost of living, job market), upbringing location, and forecasted trends in CPI and UPI. This analysis generates a 'Suitability Score' for each state.

### Visualizations

The `Visualizer` class in `src/visualizations.py` provides a comprehensive suite of functions for creating interactive data visualizations using Plotly and Folium:

- **`plot_time_series`**: Generates interactive line plots to display trends over time.
- **`plot_bar_chart`**: Creates bar charts for comparing categorical data.
- **`plot_heatmap`**: Produces heatmaps to visualize data intensity across two dimensions, useful for showing correlations or distributions.
- **`plot_choropleth`**: Renders interactive choropleth maps of India, enabling the visualization of state-wise data (e.g., CPI, UPI, suitability scores) with custom hover information and conditional styling.
- **`plot_comparison`**: Creates bar charts specifically for comparing different categories or metrics.
- **`plot_multi_line`**: Generates multi-line charts to display and compare multiple time-series datasets on a single graph.
- **`plot_inflation_heatmap`**: A specialized heatmap function for visualizing inflation rates across months and years, providing a clear overview of inflation trends.
- **`plot_historical_vs_prediction`**: Creates a comparative line chart that overlays historical data with forecasted values, allowing for easy assessment of prediction accuracy.

## Assumptions

- **Data Completeness**: It is assumed that the provided raw data (CPI, UPI, etc.) is largely complete and representative of the underlying economic indicators.
- **Data Accuracy**: The accuracy of the analysis and predictions is dependent on the accuracy of the input data.
- **Stationarity**: For time-series analysis and predictions, it is assumed that the underlying processes generating the data are stationary or have been made stationary through appropriate transformations.
- **Model Limitations**: Any predictive models used are subject to their inherent limitations and assumptions (e.g., linearity, independence of errors).