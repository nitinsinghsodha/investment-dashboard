# Investment Analysis Dashboard

## Architecture
This web application is designed as a lightweight, data-driven dashboard using **Streamlit** for the frontend and **yfinance** for the data layer.

### Core Components
1.  **Frontend (`app.py`)**: 
    -   Built with Streamlit for rapid development and clean UI.
    -   Uses a customized "Premium" dark theme with CSS injections.
    -   Handles user input (Ticker Symbol) and renders Pivot Tables and Charts.
2.  **Logic Engine (`finance_engine.py`)**:
    -   Decoupled logic layer.
    -   **Data Acquisition**: Uses `yfinance` to fetch Balance Sheet, Income Statement, and Cash Flow.
    -   **Data Transformation**: Aligns disparate financial statements by year and pivots them into a Metrics x Years format.
    -   **Investment Analysis**: Evaluates core metrics against thresholds (ROCE > 15%, Revenue Growth > 0, etc.) to generate a score-based recommendation.

## Setup & Run
1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the application:
    ```bash
    streamlit run app.py
    ```

## Investment Logic
-   **ROCE**: Target > 15% for high quality business.
-   **Growth**: Revenue growth trend over 5 years.
-   **Cash Flow**: Positive and growing Free Cash Flow (Operating Cash Flow - CapEx).
