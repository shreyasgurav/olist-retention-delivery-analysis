# Memo: what to fix first at Olist

**To:** Head of Operations and Head of Growth
**From:** Shreyas Gurav, analyst
**Data:** Olist public dataset, 98,207 valid orders, Jan 2017 to Aug 2018 for trends

## Situation

Olist grew from 787 orders in Jan 2017 to 6,000 to 7,000 orders a month in 2018. Almost all of this came from new customers. Only 2.17% of customers ever bought on a second day, and they bring 4.21% of GMV. Bad reviews (1 or 2 stars) are 12,272 of the 95,824 delivered orders with a review.

## Three findings

1. **Late delivery is the clearest driver of bad reviews.** 6.8% of delivered orders arrive late. Late orders get a bad review 62.4% of the time, against 9.3% for orders on time (p < 0.001). If late orders reviewed like on-time orders, there would be up to 3,392 fewer bad reviews, about 27.6% of all bad reviews. This is an upper bound, because late orders may differ in other ways.
2. **Lateness is a regional and seasonal problem, not a product problem.** Late rates range from 4.0% (PR) and 4.5% (SP) to 21.4% (AL) and 17.4% (MA). By category the spread is only 4.3% to 8.1%. Lateness spiked to 12.4% for Nov 2017 orders (the Black Friday month) and 19.0% for Mar 2018 orders.
3. **Orders split across several sellers go badly even when "on time".** These orders get a bad review 47.2% of the time (1,261 orders), and half of their bad comments say an item is missing. Orders with several items from one seller: 23.6%. One item: 11.3%.

What I could **not** show: that a late first order makes customers less likely to return. Repeat rate within 180 days was 1.61% after a late first order and 2.03% after an on-time one, but this gap is not statistically significant (p = 0.077). Repeat buying is too rare in this data to measure the effect well.

## Three recommendations

1. **Operations: fix the worst states and peak seasons first.** Review carrier capacity and delivery estimates for the states with the highest late rates (AL, MA, SE, PI, CE and BA in the Northeast, plus RJ, which has the second most orders after SP), and plan extra capacity before Black Friday. Start with the 49 sellers flagged "at risk" in the seller scorecard (late rate 14.6%, 6.6% of scorecard revenue), since seller handling time is the strongest early warning sign.
2. **Product and operations: make multi-seller orders clear to the customer.** Show "this order arrives in N parcels" at checkout and in tracking, and mark an order delivered only when every parcel has arrived. First confirm the "partial delivery" explanation with shipment-level data.
3. **Customer service: pilot proactive contact using the at-dispatch model.** Contacting the riskiest 10% of orders reaches about 25% of future bad reviews, with 27% of contacts being real cases (2.5 times better than random). Run it as an A/B test: half of the flagged orders get a message, half do not, and compare bad review rates.

For growth: do not build the plan on retention numbers from this data. Monthly retention after the first month is under 0.5%. If retention matters, test a second-order offer on "New high spenders" (15.6% of customers, 28.5% of revenue) and measure the result.

## Risks

- The data is from 2016 to 2018, and partly anonymised. Current numbers will differ.
- All findings are correlations. The multi-seller explanation is a hypothesis.
- The model is modest (PR-AUC 0.23 at dispatch). Most flagged orders will be fine, so contact must be cheap and polite.

## What to measure next

- Late rate by state and by seller, weekly, with an alert when a state goes above 10%.
- Bad review rate for multi-seller orders before and after the "N parcels" change.
- Bad review rate in the proactive contact test vs the control group.
- 180-day repeat rate by cohort, to see if any change moves it.

Every number here comes from `outputs/tables/` and can be rebuilt with `make all`.
