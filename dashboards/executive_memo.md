# Executive Summary

- Price per sqm tends to be at its lowest for small and large sized units. Customers seeking best price per sqm rates should avoid medium sized units.
- Highly underpriced units tend to spend a small amount of time on the market. Customers should frequently check new unit listings to ensure a low rent price for desirable units.
- Units that spend a lot of time on the market tend to have low demand, high price uncertainty, and a wide range of similar choices. Customers should feel encouraged to negotiate rent price on these units.
- The top 15 districts for underpriced units are also the top 15 districts for negotation leverage. Customers seeking the best value deals should focus on these districts.

# Key Findings

## Price per sqm reaches a peak at 150 m<sup>2</sup>.

Across all listings, price per sqm tends to increase as size approaches 150 m<sup>2</sup>, and price per sqm decreases as size increases after 150 m<sup>2</sup>. The cost of moving to a larger unit is high for small sized units, but the cost is low for high sized condo units. Customers place a high value on unit size up to a certain threshold, where adding more size does not directly transfer to higher unit value. This signals that customers seeking small and large sized condo units obtain better price per sqm offers than customers seeking medium sized units. 
* Unit distribution: Most units tend to be smaller than ~100 m<sup>2</sup>.
* Price per sqm: Average price per sqm is $35.
* Price per sqm Trend: Tends to increase up to ~150 m<sup>2</sup>, and decrease for units of higher sizes after that.



<img src="figures/executive_summary_price_per_sqm.png" alt="Price per sqm by unit size" style="width:100%;">



## Highly underpriced units tend to be small and/or have a short time on the market.

The price efficiency score across all listings has high variance during the listings' early days in the market, and tend to converge as the listings spend more time on the market. Underpriced listings do not spend a large amount of time on the market. 
And most underpriced listings tend to be smaller than 100 m<sup>2</sup>. This suggests customers seeking small underpriced listings will have to engage in competition with a significant amount of other customers.

* Price Efficiency Score: Units that spend a large amount of time on the market are unlikely to be underpriced, and more likely to be overpriced.
* Unit Size: Small units tend to be underpriced, while larger units are more likely to be overpriced.
* Rent Price: Average rent price is $3,840.

<img src="figures/price_efficiency.png" alt="Price Efficiency by days list and size" style="width:100%;">

## Negotiation leverage is high for small and/or long-time on the market units.

Across all listings, the more time a unit spends on the market, the more likely it is to be in low demand, overpriced, and/or in high competition with similar listings. Customers have a higher negotiation leverage for units smaller than ~100 m<sup>2</sup>.  This is representative of high competition amongst landlords, empowering customers with the ability to negotiate rent price.

Customers tend to have high negotiation leverage on large units if the units have spent a long time in the market. Large units that were not chosen by customers on its early days on the market provide customers a significant advantage during price negotiations.

* Demand Score: The average demand score is 43, indicating low customer demand on the current market likely driven by recent earthquake, geopolitical events such as unrest with bordering countries, and concerns over human traffic events.
* Price Uncertainty Score: The average price uncertainty score is 67, indicating large variance in pricing for similar units likely driven by the location of the unit.
* Choice Availability Score: The average choice availability score is 63, indicating a large availability of similarly sized units.
* Days Listed: On average, a unit spends 135 days on the market.

<img src="figures/negotiation_leverage.png" alt="Negotiation Leverage by days list and size" style="width:100%;">


## There is significant overlap between the top 15 districts based on price efficiency and the top 15 districts based on negotiation leverage.

Across all 50 districts in Bangkok, the districts with the highest unit underpricing tend to also be the districts where customers also have the highest negotiation leverage. These are districts composed primarily of small units and lack strong landlord competition within the district. This presents an opportunity for customers seeking small units to rent within these districts due to the underpricing of units and a large amount of available units.
* Price Efficiency Districts: Chom Thong, Chatuchak, Bang Rak, Bang Na, Bang Bon, Phra Khanong, Yan Nawa, Huai Khwang, Thon Buri, Ratchathewi, Watthana, Khlong Toei, Pathum Wan, Bang Kho Laem, Khlong San.
* Negotiation Leverage Districts: Phra Khanong, Chatuchak, Huai Khwang, Ratchathewi, Bang Na, Bang Rak, Chom Thong, Khlong Toei, Thon Buri, Watthana, Khlong San, Pathum Wan, Bang Kho Laem, Sathon, Yan Nawa.

<div style="display:flex; gap:10px;">
  <img src="figures/top_15_price_efficiency.png" alt="Top 15 Districts by Price Efficiency" width="50%">
  <img src="figures/top_15_negotiation_leverage.png" alt="Top 15 Districts by Negotiation Score" width="50%">
</div>


# Recommendations

- Customers should avoid seeking medium sized units when possible because small and large sized units provide much better price per sqm value.
- Customers seeking underpriced units should regularly monitor recent daily postings and/or small sized listings.
- Customers renting a unit that has spent a long of time on the market and/or a small sized unit have strong negotiation power over the price of the unit because of lower demand, higher price uncertaintity, and larger choice availability.
- Customers wanting the best rent price for the unit possible should rent in the top 15 districts for underpriced units which are also the top 15 districts for negotiation leverage.


# Assumptions & Risks

# Key Assumptions

- Retention patterns are not driven by acquisition channel as cohort retention curves are similar across channels.
- Customer behavior is stable across observed cohorts, meaning historical churn patterns are indicative of future retention expectations.
- Churn is primarily driven by value realization rather than external timing effects given the consistency of churn across months and cohorts.
- Expansion and contraction reflect true customer value perception and not temporary billing or usage artifacts.

# Key Risks and Limitations

- The available data uses the current market snapshot to drive insights which is not static and will change over the next months and years.
- The available data uses information from 2025, which was a tumultuous year for Thailand due to natural disasters and geopolitical events that usually do not occur in the region with frequency.
- The data is sourced from condos in hipflat which does not include other sources of listings or unit types.
- The available data does not contain previous rent prices for the same units or already rented units and their rent price.