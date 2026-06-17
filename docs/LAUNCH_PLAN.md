# Build America Index Launch Plan

## Account

Name: Build America Index

Handle: @BuildAmericaIndex

Bio: Scoreboard for the American Dream

Positioning: Track the gap between where Americans move, work, and form
households compared to where housing, energy, infrastructure, and industrial
capacity are truly built.

## Issue

Build America Index starts with housing abundance because housing permits are
a crisp public scoreboard for whether high-demand places let families,
workers, and builders create new homes.

## Launch Outline

- Publish one recurring monthly Census BPS housing-permits scoreboard.
- Compare builder-friendly and scarcity-producing places with the same source
  and the same month.
- Pair data posts with satire and short philosophy posts so the account feels
  empirical, sharp, and human.
- Expand from housing into energy interconnection, transmission, permitting,
  manufacturing construction, and infrastructure delivery once the initial
  data rhythm is reliable.

## Sample Posts

Data:

In April 2026, Texas authorized 16,572 new private housing units. California
authorized 9,015.

Austin authorized 1,511. San Francisco-Oakland-Fremont authorized 843.

Some places turn demand into doors. Others turn it into scarcity.

Source: U.S. Census Building Permits Survey.

Satire:

OFFICE OF TOMORROW PREVENTION: We regret to report that San Diego authorized
1,018 new housing units in April. Officials are responding swiftly with a
character hearing, coastal impact study, and emergency task force to decide if
apartments should be households.

The future has been delegated to committee.

Philosophy:

America is not a museum.

Our build rate is not just a housing statistic. It is a measure of whether the
American Dream is still allowed a physical address.

## Technical Artifact

The repo includes a Census BPS artifact that downloads the monthly state and
CBSA Excel workbooks, parses housing-unit authorizations, normalizes records,
and generates X-ready copy. The CLI command below reproduces the first data
post:

```bash
python -m buildamericaindex.cli permits post --year 2026 --month 4
```

It also includes X listening and OpenAI sentiment interfaces so the account can
track which housing, zoning, and permitting narratives resonate.

## Vision

Build America Index should become a public scoreboard for the American Dream:
simple enough to repost, rigorous enough to cite, and sharp enough to make
failure legible. The account should reward places that build and make
anti-building governance visibly expensive.
