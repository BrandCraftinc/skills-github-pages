# Module 2: Traffic & Market

Two questions: **How many people come, and from where?** (traffic) and **How many people are looking for this, and who gets them?** (market).

## A. Traffic, Measured (best)

Ask the client (through David) for read access or exports. Never ask for passwords; ask them to add an account as viewer or send an export.

| Source | Pull for the period (and the previous period for comparison) |
|---|---|
| **GA4** | Users, sessions, engaged sessions, engagement rate, top channels (Organic Search, Direct, Social, Paid, Referral), top landing pages, country/city split, key events / conversions (form, call, WhatsApp click) |
| **Google Search Console** | Clicks, impressions, CTR, average position; top queries; top pages; queries with high impressions + low CTR (title/description fixes); pages with position 8-20 (close to page 1) |
| **Google Business Profile insights** | Views, searches (direct vs discovery), calls, direction requests, website clicks |
| **Social / ads accounts** | See modules 5 and 6 |

If exports arrive as CSV/XLSX, analyse them with the **xlsx** skill or Python; keep the raw file.

## B. Traffic, when there is no access

Do **not** guess a visitor number. Instead report:

- **Observed** signals: brand search result quality, number of indexed pages, review velocity, social engagement.
- **Indicative** estimates only if a tool shows one (e.g. Similarweb's public page). Write: "Indicative only. Similarweb estimates ~X visits/month (seen 12 Dec 2026); small sites are often under-reported or not covered."
- Recommendation: set up GA4 + Search Console (a quick win, usually free).

## C. Market demand

For the client's 5-15 most important service + place keywords (e.g. "accounting firm Kigali", "cabinet comptable Goma", "real estate Kampala"):

1. **Google Trends** (trends.google.com): interest over 12 months for the country, seasonality, rising related queries. It is an index from 0 to 100, not volume; say so.
2. **Search volume**: if the client has Google Ads, use Keyword Planner ranges (**Measured**, as ranges). Otherwise any third-party volume is **Indicative**.
3. **Google autocomplete & "People also ask"**: real phrasing customers use. Record the language used.
4. **Who wins the query**: for each keyword, record the top 3 organic results, whether there is a Map pack and who is in it, and whether there are ads. Note location and date (results are personalised).
5. **Share of search (simple)**: count how many of the priority keywords the client appears for on page 1, and compare with each competitor.

## Output

- Table: keyword | language | Trends signal | volume (with source label) | client position | top competitor | map pack? | ads?
- 3-5 market insights (seasonality, rising terms, under-served queries, language opportunities).

## Scoring

- **5**: Measured growth, healthy organic share, ranks for most priority terms.
- **3**: some visibility, mixed results, or no data but decent public signals.
- **1-2**: invisible for priority terms; no analytics in place.
- If no measured data and little public signal, score on what is observed and state the limitation.
