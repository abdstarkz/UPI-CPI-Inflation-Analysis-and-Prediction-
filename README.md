# UPI and CPI Analysis Dashboard

This project provides an interactive dashboard for analyzing Unified Payments Interface (UPI) and Consumer Price Index (CPI) data in India. The dashboard allows users to visualize trends, compare states, and forecast future economic indicators using Streamlit, Plotly, and Pandas.

## Features

*   **Interactive Visualizations:** Explore UPI transaction volumes, CPI trends, and inflation rates through dynamic charts and maps.
*   **State-wise Analysis:** Compare economic indicators across different Indian states.
*   **Forecasting:** Predict future UPI and CPI values using Linear Regression and ARIMA models.
*   **User-friendly Interface:** Built with Streamlit for an intuitive and responsive user experience.

## Project Structure

*   `dashboard.py`: The main Streamlit application file.
*   `src/data_processing.py`: Contains functions for data loading, cleaning, and transformation.
*   `src/visualizations.py`: Contains functions for generating various plots and maps using Plotly.
*   `src/predictions.py`: Implements the forecasting models (Linear Regression, ARIMA).
*   `data/raw/`: Stores the raw CPI, UPI, and inflation datasets, including `india_states.geojson` for geographical mapping.
*   `requirements.txt`: Lists all Python dependencies.

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/abdstarkz/UPI-CPI-Inflation-Analysis-and-Prediction-.git
    cd UpiAnalysis
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    ```

3.  **Activate the virtual environment:**
    *   **Windows:**
        ```bash
        .\venv\Scripts\Activate1.ps
        ```
    *   **macOS/Linux:**
        ```bash
        source venv/bin/Activate1.ps
        ```

4.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## How to Run the Application

1.  **Ensure your virtual environment is activated.**
2.  **Run the Streamlit application:**
    ```bash
    streamlit run dashboard.py
    ```

3.  The application will open in your web browser, usually at `http://localhost:8501` or `http://localhost:8502`.

## Data Sources

*   Consumer Price Index (CPI) data
*   Unified Payments Interface (UPI) data
*   Inflation data
*   Geographical data for Indian states (`india_states.geojson`)
*   check with curl file convertion to csv

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for any bugs or feature requests.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.