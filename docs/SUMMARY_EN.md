# Business Performance Intelligence: English summary

A fictional retailer grew revenue by 9.4% in 2025 and saw net profit fall by 26.2%. I built this project to find out why, using PostgreSQL, SQL, Power BI and DAX. All data is synthetic, generated with a fixed seed.

## What I found

Net profit fell from €168,207 to €124,084. I split the €44,122 drop into eleven factors, product by product, and they add up exactly.

- Discounts and campaign spending took €92,571. One campaign, "Semana Louca", offered 35% off, cost €42,846 and returned €6,074 in gross profit. Its ROAS was 2.22, which looks fine until you subtract the cost of the goods.
- Product costs took €72,117, about the same as higher prices had added. Home and Kitchen was hit hardest: its gross margin went from 44.0% to 35.1%.
- The Setúbal store lost 16.7% of its revenue. After allocating head office costs it looks loss-making, but it still contributes €6,548 a year. Closing it would lower total profit.

I recommend dropping that campaign format and raising Home and Kitchen prices by 5%. Together they are worth about €43,414 a year after tax. That assumes stable volume and that none of the campaign sales would have happened without the campaign. It is an impact estimate, not a forecast.

## How it is built

- A Python generator creates 110,344 sales over three years for 15 stores and one online channel. It plants errors on purpose.
- PostgreSQL loads the files, logs and rejects the bad rows, and builds a star schema with 10 dimensions and 7 fact tables.
- Power BI has seven analysis pages, plus methodology and transaction details. It includes synced filters, drill-through and what-if parameters.
- SQL covers RFM segmentation, ABC classification, anomaly detection and the profit breakdown.

## How I checked it

Every KPI was written twice, in DAX and in independent SQL that reads different tables. I compared 37 KPIs across 6 filter contexts: 222 comparisons, no differences. There are also 35 automated tests.

## Limits

The data is invented, so the value is in the method. The analysis measures how much each factor weighs, but it does not prove what caused it. Price and volume are treated as independent.

The report and documentation are in Portuguese. The project was built with support from AI tools.
