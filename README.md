# Bantay Presyo Interactive Dashboard

A starter Streamlit dashboard for the BSIS Capstone 1 study on agricultural
commodity price monitoring at the San Francisco Public Market, Agusan del Sur.

## Files

- `app.py` - Streamlit dashboard application.
- `requirements.txt` - Python package dependencies.

## Requirements

- Python 3.9 or newer
- Internet connection for the initial package installation

## Installation and running

1. Extract the ZIP file.
2. Open Command Prompt or a terminal inside the extracted project folder.
3. (Optional but recommended) Create and activate a virtual environment.
4. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

5. Run the dashboard:

   ```bash
   streamlit run app.py
   ```

6. A browser tab should open. Upload the cleaned Bantay Presyo CSV file in
   the left sidebar.

## Expected CSV columns

The uploaded CSV must contain these columns:

- `Date`
- `Commodity_Group`
- `Commodity`
- `Unit`
- `Low_PHP`
- `High_PHP`
- `Prevailing_PHP`
- `Average_PHP`

The app can also use an optional `Specification` column.

## Dashboard features

- Monitoring date, commodity group, and commodity filters
- Summary counts for Rising, Stable, and Falling observed trends
- Historical prevailing-price line chart
- Latest Price Watch table
- Rule-based alerts for price changes greater than +5% or less than -5%
- Download of filtered records as CSV

## Important research note

This is a prototype dashboard. The current trend labels are calculated from
observed consecutive price records for the same commodity, specification,
and unit. They are **not machine-learning predictions**.

The first observation for each commodity cannot be classified because there
is no earlier price for comparison. The ±5% threshold is a provisional rule
and must be reviewed and justified in the research methodology.

For the final study, train and evaluate the selected classification models
using a sufficiently large, cleaned, chronological dataset. Only display
machine-learning predictions after the models have been developed and
evaluated.
