Swiss voters turn down nine in ten of the ideas citizens put on the ballot. Of 246 popular initiatives voted on between 1893 and November 2026, 27 passed. This dataset lists all 710 questions put to a national vote since 1848, with turnout, yes share, how the cantons split and the subject.

## What stands out

- **For 33 years, no initiative passed.** Between September 1949 and November 1982 40 in a row failed. Since 2000 they have passed 15 of 119, most recently the Fireworks Initiative on 29 November 2026, with 60% of the vote and every canton.
- **Parliament does far better.** Of the proposals that had to go to a vote, mostly constitutional changes, 75% passed. So did 58% of the laws and treaties that opponents forced to one.
- **Ten times, the people said yes and the cantons said no.** Constitutional changes usually need both. The latest was the 2020 initiative on corporate responsibility abroad: 50.7% of voters, but only 8.5 of 23 cantons.
- **Turnout has run from 27% to 86%.** The high was in 1922, on a one-off wealth tax that 87% rejected. The low was in June 1972, on protecting the currency.
- **The closest result, by share of the vote, was a 2017 VAT rise for pensions.** It lost with 49.95% yes, about 2,400 votes short out of 2.5 million.

## Data

- `data/votes.csv`: one row per question, with a link to its Swissvotes page.
- `data/tie-breaks.csv`: the four tie-break questions asked in case an initiative and its counter-proposal both pass. None has decided a result.

## Caveats

- **Votes to come are listed as `pending`.** Five are set for 28 February 2027; our counts leave them out.
- **An initiative and its counter-proposal are two rows.** The Federal Statistical Office numbers them as one vote, which gives 693 instead of 710.
- **Until 1987 voters could not say yes to both.** That held down the yes share of initiatives with a counter-proposal.
- **Only men could vote until February 1971.** That year the electorate more than doubled, from 1.7 to 3.6 million.
- **Not every vote needs the cantons.** Optional referendums need only a majority of voters.
- **One result was later annulled.** The Federal Supreme Court struck down the 2016 "marriage penalty" vote in 2019. It is listed as rejected, as in Swissvotes, and counted in the 246.
- **Some fields are blank.** Turnout starts in 1879. Yes and no counts stop in March 2024. About 500 votes before 2007 have no English title.

## Source and licence

Swissvotes (2026): Swissvotes – the Database on the Swiss Popular Votes: Dataset. Année Politique Suisse, University of Bern. Online: [www.swissvotes.ch](https://swissvotes.ch/page/dataset). Accessed 23 December 2026. Licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). DataHub kept a small set of columns, translated the codes and moved the tie-breaks to their own file. Canton counts come from the Excel file, because the CSV rounds half cantons up in 76 votes.

## Upkeep

Updated weekly, when there is anything new. Switzerland usually votes up to four times a year, next on 28 February 2027, and Swissvotes had the November 2026 results within a day. The figures above run to 29 November 2026.
