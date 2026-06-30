# Green-AI Sentinel

An autonomous, model-based rational agent designed to optimize machine learning training pipelines by treating temporal scheduling and geographic placement as active computational constraints. Rather than providing passive, post-hoc carbon reporting, the Sentinel leverages real-time grid telemetry and hardware-level intervention to dynamically minimize carbon footprints.

---

## Core Project Overview

### The Issue
Traditional machine learning infrastructure treats carbon emissions as a fixed, unalterable background expense. Compute jobs are optimized entirely for execution speed or raw hosting costs, completely ignoring massive fluctuations in power grid cleanliness throughout the day or across regions. Furthermore, existing carbon counters rely entirely on self-reported software approximations without zero-trust verification, making them easy to manipulate and incapable of proving real hardware power-down events.

### What We Have Done
We engineered an intelligent, model-based rational agent that reads live telemetries from localized hardware performance counters (utilizing pynvml and psutil) alongside live international grid emission data. Instead of just tracking footprint post-computation, our agent acts on environmental triggers dynamically to scale, shift, or cap active training workloads on-the-fly, logging all verified drops onto an immutable system ledger.

### What the Repository Contains
* app.py: The main interface entry point containing our Streamlit dashboard, low-level system sensor polling, and active optimization loops.
* config.py: The centralized policy manager housing our mathematical scaling constants, baseline math rules, and hardware power caps.
* data/datasets/: The raw source material behind the whole analysis. This is where the actual Ember monthly carbon-intensity and electricity-generation breakdowns for India, the World, and multiple other regions live, alongside the India Power Map workbook, two separate Electricity Power Generation exports, the CEA's January 2026 coal generation report (monthCoal1-2026-Jan.pdf), and a couple of reference screenshots (5 DAY STATS, 5 DAYS, and the Ember chart export) we used while sanity-checking the numbers by eye before trusting them in code.
* data/results/: Everything the analysis actually produced once we'd processed the raw datasets above. GreenAI Sentinel Master Analysis.csv and GreenAI Sentinel Statistical Establishment.csv hold the core mean/variance findings, monthly variance analysis.csv breaks that down by month, GreenAI Sentinel Unified Results.csv is the single consolidated file (280 rows, 35 columns) that ties every dataset together with the agent's recommended actions baked in as a column, and final agent decision matrix.csv is the most agent-facing file in the whole repo: it lays out the four strategies side by side (Spatial Shift, Hardware Throttling, Temporal Shift, Immediate) with their carbon cost, time cost, and a computed utility score, so the agent's choice of strategy at any given moment can be traced back to an actual number rather than a guess.
* data/results/plots/: Every plot generated from the analysis above, rendered in a plain academic style rather than a flashy dashboard look, since the goal was for these to read like genuine research figures rather than marketing material.
* data/Data Analysis report.docx: Comprehensive empirical data log mapping statistical insights across global and national energy grids.
* documentation/Project Report.docx.pdf: The official academic college project submission manuscript detailing our architecture, hardware blueprints, and code implementation design.

---

## Technical Documentation & Research Artifacts
The repository includes two comprehensive documentation files within our project tracking directory:

1. **The Data Analysis Report (`data/Data Analysis report.docx`):** Focuses entirely on statistical telemetry profiles. This contains our deep empirical evaluation of grid baseline means, standard deviation volatilities, and emission variances across datasets like Ember Global and CEA regional coal logs.
2. **The Comprehensive Project Report (`documentation/Project Report.docx.pdf`):** The primary academic report compiled for our college evaluation board. This document covers our rational agent logic designs, hardware sensor wire configurations, interface schemas, code block breakdowns, and performance testing conclusions.

---

## Optimization Levers and Mitigation Strategies

The agent reduces machine learning carbon footprints through four distinct operational vectors depending on scheduling deadlines and environmental grid data:

1. Temporal Shifting (The India Duck Curve Effect): Grid carbon intensity varies wildly in a 24-hour window. In solar-reliant markets like India, heavy renewable generation during midday drops intensity to ~510 gCO₂/kWh, before spiking back to a coal-heavy baseline of ~745 gCO₂/kWh during evening peaks. The agent tracks this data to automatically pause or delay non-urgent training runs to lock in immediate emission drops.
2. Spatial Migration (Cross-Border Workload Routing): Geographic baseline differences offer massive optimization opportunities. Because a coal-heavy grid has an operational footprint exponentially higher than a hydro/wind-stabilized infrastructure (like Sweden at 24 gCO₂/kWh), the agent uses a checkpoint-restart framework. It serializes model weights (.pt files) and routes the workload across clean regional borders if the local grid profile degrades.
3. Hardware Dimming (Dynamic Power Capping): When networks are too slow to migrate large files or timeline urgencies prevent temporal delays, the agent directly throttles local hardware. Interfacing with underlying device drivers, it drops processing cluster power caps from 11.3W down to 1.2W during unstable grid peaks, keeping the pipeline running safely while minimizing net wattage draw.
4. Model Distillation (Dynamic Architecture Scaling): If a training task is highly urgent and cannot be delayed or shifted while the grid is dirty, the agent applies an internal structural compression check. It automatically steps down model parameter configuration frames on-the-fly (scaling power states down by a factor of 0.85) to force execution profiles into a lighter compute layout.

---

## Statistical Analysis Ground-Truths

Our policy decisions are validated using empirical tracking across four core datasets: Ember Global, CSEP High-Frequency India, NITI Aayog ICED, and CEA Regional Coal Reports.

* Net Carbon Emission Reduction: Realized a ~96% drop in absolute carbon output across verified testing runs.
* National Grid Baseline (mean): Grounded against a mean baseline intensity of 685.82 gCO₂/kWh.
* Intra-Day Volatility (standard deviation): Recorded an hourly standard deviation of 84.1 gCO₂/kWh, proving the variance that justifies temporal shifting.
* Cross-Border Delta: Shifting workloads from a baseline Indian grid to clean Swedish environments yields a ~94% direct emission drop.

This is the part of the project that almost never makes it into a README, but it's really the backbone of everything else here, so it's worth walking through properly instead of just dropping a number and moving on.

### Where the Numbers Actually Come From

Before the agent could make a single decision, it needed something to compare a live reading against. A figure like "650 gCO₂/kWh" on its own doesn't tell you anything; it could be a great reading or a terrible one depending entirely on which grid you're looking at and what time of year it is. So the first real engineering task on this project wasn't writing the agent at all, it was building a statistical picture of how carbon intensity actually behaves over time and across geography, using real published data rather than guesswork.

We pulled from four sources for this. Ember's global monthly dataset gave us the worldwide comparison layer, going back to 2018, and it's what let us say with confidence that India's grid runs about 38% dirtier than the world average, and roughly twenty-seven times dirtier than Sweden's. CSEP's high-frequency Indian grid data, collected at five-minute intervals, is what actually let us see the Duck Curve in detail rather than just hear about it as a concept. NITI Aayog's ICED projections told us where India's coal dependency is headed over the next few years, and the CEA's regional coal reports let us break India apart into its five grid zones so we could see that the Eastern grid runs about 303 gCO₂/kWh dirtier than the North-East. None of these are toy datasets; they're the same sources energy researchers and policy analysts actually use, and the raw files themselves, the Ember monthly carbon-intensity exports for India and the World, the full electricity-generation breakdowns by source, the India Power Map workbook, and the CEA's January 2026 coal report, all sit in `data/datasets/` exactly as they were downloaded, so anyone who wants to re-run or audit the analysis from scratch can start from the same place we did.

### The Unified Results CSV

Once all four datasets were processed, cross-validated, and run through the carbon intensity formula and the mean/standard deviation calculations, we consolidated everything into one file: `GreenAI Sentinel Unified Results.csv`. It lives in `data/results/` alongside the other audit artifacts the agent produces during runtime, but unlike those logs, this file isn't something the agent writes, it's something the agent reads from.

The file holds 280 rows and 35 columns, and every row is tagged by one of four data types so you can tell at a glance whether you're looking at a raw monthly time-series point, a regional snapshot, a statistical summary, or a derived negotiation boundary. Alongside the raw carbon intensity numbers, we precomputed a handful of columns that the agent (or really, anything built on top of this data) would need without having to recalculate them every time: the delta against Sweden's baseline, the delta against France's, a rough estimate of how much carbon would be saved by spatially shifting from that exact reading, a volatility tier, a grid classification, and a column we called `Agent_Recommended_Action`, which is essentially our own hand-derived label for what a rational agent should do given that specific reading. That last column in particular was built with an eye toward model training down the line, since it gives you something to predict against rather than just numbers to stare at.

### The Final Agent Decision Matrix

There's one more file in `data/results/` worth calling out on its own, because it's the closest thing in this repo to watching the agent actually think: `final agent decision matrix.csv`. Where the unified results file is about characterizing the grid, this one is about characterizing the choice. It lays out the four strategies the agent can pick between, Spatial Shift, Hardware Throttling, Temporal Shift, and Immediate execution, side by side, each with its own carbon cost, time cost, and a computed utility score. The Spatial Shift row, for instance, comes out with a carbon cost of roughly 110 gCO₂ against a time cost of 8.5, giving it a utility of about -4.6, while running Immediately carries a carbon cost north of 2700 gCO₂ and a utility close to -136. The agent isn't guessing when it picks Spatial Shift over the others; the utility column is the actual tie-breaker, and this file is what that tie-breaker looks like written out in full.

### Turning the Numbers Into Pictures

Numbers in a spreadsheet are convincing, but they don't really land until you see them. So alongside the CSV, we generated a set of plots that walk through the same findings visually, and they live in `data/results/plots/`. None of these are decorative; each one corresponds to a specific claim made in the data analysis report.

There's a plot showing the mean and standard deviation side by side across every scale we analyzed, monthly, daily, and hourly, for both India and the comparison regions, which makes it immediately obvious that the hourly variance in India dwarfs everything else. There's a regional comparison chart laying out where every country in our dataset sits relative to India, with error bars showing how stable or unstable each grid actually is. There's a monthly time-series plot tracking India's carbon intensity from 2023 through 2025, which is where you can actually see the August dip happening year after year rather than just reading that it happens. There's the Duck Curve plot itself, the one that probably matters most operationally, showing the full 24-hour swing with the solar dip and the evening ramp clearly marked. There's a chart breaking India apart by its five internal grid regions, since the gap between the Eastern coal belt and the hydro-rich North-East turned out to be large enough to matter on its own, even before you bring another country into the picture. There's a scatter plot positioning every country in our dataset by mean intensity against volatility, which is genuinely one of the more useful things to look at if you're trying to decide where a clean migration target should be. There's a seasonal heatmap laid out by year and month so the monsoon effect is visible as a literal cool patch on the grid. And finally there's a savings chart that walks through the cumulative effect of stacking temporal shifting on top of spatial shifting, going from India's evening peak baseline all the way down to a verified Swedish reading.

All of these were redrawn in a plain, muted, gridlined academic style on purpose rather than a flashy dashboard look, since the goal here was for the plots to read like genuine research output rather than a marketing deck.

### What This Actually Buys the Project

The honest reason this section exists is that the agent's decision logic, the thresholds for temporal shifting, the 500 gCO₂/kWh trigger for spatial migration, the choice of August as a seasonal scheduling window, none of those numbers were picked arbitrarily. They came directly out of this analysis. So if you're trying to understand why the agent behaves the way it does, or if you want to extend it, retrain a model on top of it, or just sanity-check a decision it made, the unified CSV and the accompanying plots in `data/results/` are the place to start. They're the paper trail behind every threshold baked into `config.py` and every strategy branch inside `app.py`.

---

## Global Scaling Strategy and Commercial Viability

To scale this into an economically viable enterprise platform, the Green-AI Sentinel hooks directly into corporate voluntary carbon offset credit networks.

```
+------------------------+      Telemetry      +------------------------+
|  Multinational Data    | ------------------> |   Green-AI Sentinel    |
|   Center Clusters      | <------------------ |   Orchestration Agent  |
+------------------------+   Dynamic Policy    +------------------------+
                                                            |
                                                            | Verifiable Savings
                                                            v
+------------------------+                     +-------------------------+
|  Corporate Revenue     | <------------------ |  Carbon Credit Markets  |
|  via Voluntary Offsets |  Tokenized Offsets  | (Verra / Gold Standard) |
+------------------------+                     +-------------------------+
```

### 1. Verifiable Hardware-Aware Auditing
Voluntary Carbon Markets require ironclad, verifiable data before issuing tradable carbon credits. Because the Sentinel logs real-time hardware sensor drops simultaneously alongside network IP verification checks, it builds an un-spoofable audit trail that satisfies rigorous corporate validation audits.

### 2. Monetizing Carbon Offsets
Every metric ton of carbon dioxide equivalent (tCO2e) avoided by the agent's spatial, temporal, dimming, or distillation strategies can be bundled and issued as certified carbon credits through major registries (like Verra or Gold Standard). Enterprises trading these offsets generate clean financial incentives out of avoided emissions.

### 3. Hyperscale Data Center Arbitrage
By deploying this agent layer across multinational data center providers, facility management companies can run global carbon arbitrage. Asynchronous processing blocks, such as large language model retraining or big data pipelines, are automatically routed to the absolute cleanest, most power-efficient nodes on Earth in real time. This allows providers to sell premium, verified "Zero-Carbon Compute" blocks to corporate enterprise clients while capturing high-margin revenue on the global carbon credit market.

---

## Installation and Execution

### 1. Requirements Setup
Initialize all system dependencies and performance counter monitoring packages via pip:

```
pip install -r requirements.txt
```

### 2. Run the Frontend Dashboard
Launch the primary orchestration application context locally:

```
python -m streamlit run app.py
```
