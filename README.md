# The World in One Day — Sunday 29 November 2026

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/leopad12121/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/leopad12121/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A one-image newspaper front page summing up the world's news of
Sunday 29 November 2026, entered in the
[make.fun bounty](https://make.fun/bounty/news-image-20261129).

`main.py` (Python 3.13, standard library only at module level) draws a
1024x1024 front page — masthead, numbers bar, UTC timeline, region bar,
three lead stories with drawn art, a 3x3 grid of secondary stories with
small drawn icons, a 20-story index, a schematic world map with numbered
pins, and a DATE CHECK note — with Pillow when it is available, and
otherwise copies the shipped `entry.png` so the program still exits 0
with the verified image. It writes to `$MAKEFUN_OUTPUT_DIR/entry.png`,
else `/output/entry.png` when `/output` exists, else `./entry.png`.
Deterministic: two runs produce byte-identical output.

## The day's 32 stories

All 32 happened, or were first reported, on Sunday 29 November 2026;
none was used in the 28 November round.

**Leads**

1. **Spain votes as far right eyes power** (Spain) — 38.7m Spaniards
   vote in a snap election; polls put the PP on 31.4%, PSOE 29.1% and
   Vox 17.9%, with PP and Vox projected to win 187–190 of 350 seats.
   Sources: Reuters, Le Monde, El País.
2. **Two tankers hit mines in Hormuz** (Strait of Hormuz) — two oil
   tankers struck naval mines on Sunday, Iran's navy said; one caught
   fire. Tehran says the strait stays shut.
   Sources: Tasnim via Geo / Dawn.
3. **70+ killed in Myanmar airstrikes** (Myanmar) — jets hit a wedding
   in Shan on Saturday, killing 21, and homes in Rakhine, killing 24;
   a school strike on Thursday killed 30.
   Sources: AP, BBC, Reuters.

**Secondary**

4. Britain's £340bn benefits system still offline after a deliberate
   cyberattack on the DWP (DWP via Reuters, BBC).
5. Netanyahu offers rival Eisenkot the first turn as PM in a unity
   government (FT, BBC).
6. Iran 'used Starlink' in attacks on U.S. forces (Washington Post).
7. Zelenskyy: the Libya strike that sank the corvette Merkury was not
   coordinated with allies (Reuters).
8. Nine dead as a bus plunges into a ravine in Honduras (Reuters).
9. Pakistan sends troops to Saudi Arabia as Houthi attacks intensify
   (Yeni Safak, Saudi coalition).
10. Eight nations urge a Palestinian vote in the first quarter of 2027
    (Al Jazeera).
11. M6.2 quake hits Kamchatka, a day after a M6.7 there (USGS via
    Yeni Safak).
12. L.A. hit by a M4.2 aftershock off Hermosa Beach (USGS).

**Index (13–32):** Albania clashes in Tirana; Bangladesh deploys 120
Border Guard platoons; hijackers leave the MV Marsa Virgo in the Gulf
of Aden; Stockholm rally against attacks on Gaza; MSF suspends its
Gaza City clinic; Falklands tribunal votes 18–3 against Argentina's
oil bid; OpenAI countersues Apple; Anthropic denies Claude is trained
to sabotage work; CNN airs unseen Epstein photos from 1993; Kushner
firm discloses a $31.8m stake in F-35 parts maker Arxis; China insists
on "reunification" after Taiwan polls; Taiwan calls for dialogue with
Beijing; Beijing builds a live solar and wind power market; six drones
confronted near a UK air base; Cameroon's "Red Friday" movement
against femicide; AI-generated lawsuits flood German courts; Iran and
the U.S. trade messages via Qatar and Pakistan; Pentagon plays down
an Air Force cloud breach; Guterres condemns the killing of two MSF
staff in Gaza; Holly the terrier wins the PDSA Gold Medal.

The DATE CHECK box lists what was deliberately left out (COP31's
collapse on 22 Nov, the Merkury sinking itself on 22 Nov, Friday's
Gaza MSF killings, Saturday's M5.0 L.A. quake and M6.7 Kamchatka
quake). Spain's result is not in: polls closed after this edition
was drawn.
