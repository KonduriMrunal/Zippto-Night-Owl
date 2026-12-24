# ZIPPTO NIGHT OWL
## M7 – AI Judgment and Responsible AI Usage

### 1. Where AI Helped

AI assistance was used throughout the project to improve development speed and analytical understanding.

- **Data cleaning:** Helped identify duplicate records, inconsistent city names, mixed timestamp formats, and test orders.
- **Data analysis:** Assisted in developing Python and Pandas logic for business metrics and contribution margin calculations.
- **Experiment analysis:** Helped structure the comparison between free-delivery and control groups, including order-frequency lift and statistical significance testing.
- **Dashboard development:** Assisted in building interactive Streamlit filters, Plotly charts, and KPI sections.
- **Business interpretation:** Helped translate analytical results into business recommendations for the CFO.

### 2. How AI Results Were Verified

AI-generated suggestions and calculations were not accepted without validation.

The following checks were performed:

1. Compared row counts before and after duplicate removal.
2. Verified that no duplicate order IDs remained after cleaning.
3. Checked timestamp conversions using sample UTC and IST records.
4. Reconciled refund records with their original delivered orders.
5. Verified financial calculations against the supplied cost sheet.
6. Compared experiment results with independently calculated customer-level metrics.
7. Checked dashboard KPIs against notebook outputs.

### 3. One Instance Where AI Was Wrong

During dashboard development, an initial AI-generated experiment chart counted all orders rather than only night orders.

This produced incorrect experiment figures because daytime orders were included.

**How it was corrected:**

The dataset was filtered using the `time_period == "Night"` condition before calculating experiment metrics.

The corrected results were:

- Control night orders: 13,589.
- Free-delivery night orders: 15,754.
- Control orders per assigned customer: 0.6501.
- Free-delivery orders per assigned customer: 0.7467.
- Corrected order-frequency lift: 14.85%.

This demonstrated why AI-generated code must be checked against the actual business question and dataset.

### 4. Human Oversight and Responsibility

AI was used as an assistant, not as the final decision-maker.

Important analytical decisions, including timestamp interpretation, duplicate handling, refund matching, cost allocation, and experiment validation, were checked against the dataset and project requirements.

The final business recommendations were based on verified calculations rather than AI-generated assumptions.

### 5. Conclusion

AI significantly accelerated development and helped explain complex analytical tasks. However, data validation, financial accuracy, statistical interpretation, and final business decisions required independent verification.

**Key takeaway:** AI can improve analytical productivity, but reliable business decisions require human judgment and evidence-based validation.