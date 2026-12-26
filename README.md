# CRM Sales Dashboard

I took 8,800 sales opportunities out of a CRM and built a dashboard that shows managers how their team's quarter went. Q4 2017 closed with 1,196 wins, 4.9% fewer than Q3.

[View the project page](https://gambal2.github.io/crm-sales-dashboard/)

![CRM Sales Dashboard](CRM_Sales_Dashboard_Thumbnail.png)

## The project

Maven Tech is a fictional company that sells computer hardware to large businesses. It had just moved to a new CRM, and its sales managers couldn't see their data anywhere outside that system. I played the part of one of those managers and built the view I'd want: how many deals did my team win this quarter, is that better than last quarter, and who closed them?

I worked in Python, using pandas for the analysis and Plotly for the notebook charts. There are two versions of the dashboard. One is a Dash app, and the other is a single HTML file that opens in any browser, so a manager doesn't need Python to use it.

The filters turned out to matter. Company-wide, wins fell from 1,257 in Q3 to 1,196 in Q4. Pick the West office, though, and wins went up, from 396 to 428. You'd never know that from the total.

**Tools:** Python, pandas, Plotly, Dash, HTML, CSS, JavaScript

## Objectives, tasks and how I solved them

### Objective 1: Prepare the data for analysis

**Open the sales pipeline file and get to know it**<br>
The file has 8,800 opportunities, and 4,238 of them were won between March and December 2017. All seven products sold, with GTX Basic winning the most deals (915). Some dates, values and account names were missing, so I counted the gaps by deal stage. Every one belonged to a deal that was still open, so I left them blank.

**Open the sales teams file and add each agent's manager and office**<br>
I joined the two tables on the agent's name, with a check that would stop the notebook if an agent was listed twice. I had 8,800 rows before the join and 8,800 after, and every deal had a manager.

![Share of deals with a value in each column, by stage](screenshots/03_objective_1_prepare.png)

### Objective 2: Explore the data with pivot tables

**Count opportunities won by quarter**<br>
I grouped deals by the quarter they closed in: 531, 1,254, 1,257 and 1,196. Q1 looks weak only because the closed deals start on March 1, so it's one month of results.

**Show the percentage won and lost**<br>
I used closed deals only, since an open deal hasn't been won or lost yet. The win rate was 61.7% in Q2, 61.4% in Q3 and 60.3% in Q4.

**Break wins down by sales agent**<br>
Sorted by total wins, Darcel Schlecht is well ahead with 349. Vicki Laflamme is second with 221.

**Put the quarters in columns, newest first**<br>
I flipped the first two tables and took the column order from the data, so a new quarter would move to the front without any editing.

![Pivot table of wins and win rate by quarter](screenshots/04_objective_2_pivot_tables.png)

### Objective 3: Build a dynamic dashboard

**Compare the latest quarter with the one before**<br>
A scorecard shows 1,196 wins in Q4 and the 4.9% drop from Q3.

**Show won and lost deals for the latest quarter**<br>
This is a pie chart: 60.3% won, 39.7% lost.

**Show wins by agent for the latest quarter**<br>
I used a bar chart sorted from most wins to fewest. Darcel Schlecht leads again with 94.

**Add filters for office and manager**<br>
Both filters update every visual. Choosing an office also shortens the manager list to the people who work there.

**Arrange it all under a title**<br>
The scorecard and pie chart sit on the left, with the agent ranking beside them. I compared all 16 filter combinations with the original files, and the numbers matched.

![Dashboard filtered to the West office](screenshots/05_objective_3_dashboard.png)

### Final question: Which agent on Summer Sewald's team won the most deals in Q4 2017?

**Kary Hendrixson**, with 64. Zane Levy came second with 52.

## Files

- `crm_sales_opportunities.ipynb`: the full analysis
- `crm_sales_dashboard.py`: the Dash dashboard
- `crm_sales_dashboard.html`: the HTML dashboard, which needs no Python
- `index.html`: the project page
- `sales_pipeline.csv`, `sales_teams.csv`, `accounts.csv`, `products.csv` and `data_dictionary.csv`: the data, from [Maven Analytics](https://maven-datasets.s3.amazonaws.com/CRM+Sales+Opportunities/CRM+Sales+Opportunities.zip)

## Run it yourself

```bash
pip install -r requirements.txt
python crm_sales_dashboard.py
```

Then open http://127.0.0.1:8050.
