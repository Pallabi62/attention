# Power BI Dashboard Creation Guide: AI-Based Human Attention Analytics

Since I am an AI running in a Linux server environment, I cannot directly generate or execute a `.pbix` Microsoft Power BI file for you. However, based on your request and the provided image, here is a step-by-step guide to recreating the exact professional and classical dashboard in Power BI Desktop using your existing `report_ai` CSV data.

## Step 1: Import Data into Power BI

1. Open **Power BI Desktop**.
2. On the Home ribbon, click **Get data** > **Text/CSV**.
3. Navigate to where you saved the `analytics_data_2026-07-26.csv` file from your `report_ai` folder and select it.
4. In the preview window, click **Transform Data**.
5. **Power Query Editor:**
   - Verify that the `timestamp` column is set to the **Date/Time** data type.
   - Verify that `attention_score`, `gaze_x`, and `gaze_y` are set to **Decimal Number**.
   - Click **Close & Apply** in the top left.

## Step 2: Set Up Dashboard Styling (Professional & Classical)

1. Go to the **View** tab in the top ribbon.
2. Under the **Themes** dropdown, select a clean, light theme. The default "Executive" or "Classic" themes work well for a professional look.
3. (Optional) Under the **Format** pane for the page background, you can set the color to a very light grey (e.g., `#f8f9fa`) to make the white cards pop.

## Step 3: Add Title and Subtitle

1. From the Home or Insert tab, click **Text box**.
2. Type in your main title: `AI-BASED HUMAN ATTENTION ANALYTICS`
3. Highlight the text and format it:
   - Font: Times New Roman or Georgia (for a classical look).
   - Size: 24 or 28, Bold.
   - Alignment: Left or Center.
4. Add another **Text box** for the subtitle: `Eye-Gaze & Context-Aware Attention Prediction Dashboard`
5. Format this slightly smaller (e.g., Size 16) and place it directly beneath the title.
6. Use the **Shapes** button (Insert tab) to add a simple horizontal Line (`------`) beneath the subtitle to separate the header from the data.

## Step 4: Create the KPI Cards

Your screenshot shows three specific Metric Cards.

**Card 1: TOTAL OBSERVATIONS**
1. In the Visualizations pane, click the **Card** visual (the icon with `123`).
2. Drag the `timestamp` or `attention_score` field into the **Fields** well of the visual.
3. Click the dropdown arrow next to the field name in the Fields well and select **Count**.
4. In the Format pane (the paint roller/brush icon for the visual):
   - **Callout value:** Size 35, Bold.
   - **Category label:** Turn this **Off**.
   - **Title:** Turn this **On**. Set the text to `TOTAL OBSERVATIONS`. Format as Bold, Size 14, Centered.
   - **Background:** Set to a soft red/pink hue (as seen in your screenshot) with some transparency. Add a border.

**Card 2: AVG. ATTENTION SCORE**
1. Add another **Card** visual.
2. Drag the `attention_score` field into the visual.
3. Ensure the aggregation is set to **Average**.
4. Format exactly like Card 1, but set the **Title** to `AVG. ATTENTION SCORE`.
5. Under **Callout value**, set the decimal places to `2`.

**Card 3: ATTENTION PERCENTAGE**
Since you need percentage, you'll create a quick Measure.
1. Right-click your table name in the Data pane and select **New measure**.
2. Type this DAX formula:
   ```dax
   Attention Percentage = AVERAGE('Analytics Data'[attention_score])
   ```
3. With the new measure selected, click the `%` icon in the Measure tools ribbon at the top to format it as a percentage.
4. Add a third **Card** visual.
5. Drag your new `Attention Percentage` measure into it.
6. Format the title as `ATTENTION PERCENTAGE`.

## Step 5: Add Visual Charts

To complete the dashboard, use the empty space below the cards to add context.

1. **Attention Trend (Line Chart):**
   - Click the **Line chart** visual.
   - **X-axis:** `timestamp`
   - **Y-axis:** `Average of attention_score`
2. **Head Pose Analysis (Pie/Donut Chart):**
   - Click the **Donut chart** visual.
   - **Legend:** `head_pose`
   - **Values:** Count of `head_pose`
3. **Gaze Distribution (Scatter Chart):**
   - Click the **Scatter chart** visual.
   - **X-axis:** `gaze_x`
   - **Y-axis:** `gaze_y`
   - (Optional) Use `attention_score` for Color saturation or Size to show where high attention happens.

## Finishing Touches
Ensure all visuals are neatly aligned using the red smart guides that appear when you drag visuals around the canvas. Use white backgrounds on all charts with a subtle grey border (Format > General > Effects > Visual Border) to match the KPI cards in your screenshot.
