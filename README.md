# F05 · Paired questions on healthcare consultation

Nigeria General Household Survey–Panel, Wave 5 (2023–24), public-use release v03.

**Use [Figure_1.py](Figure_1.py) for the revised manuscript.** The figure compares the condition-specific and general consultation questions for the same people. The signed difference is in percentage points. The personal-response and affirmative illness-screen groups can overlap. A difference between questions cannot identify which answer is correct.

## Draw Figure 1 from completed results

The Python script reads an existing local summary. It never calls R or reads survey microdata. Run the following in a Python environment from this repository. Replace both example paths with private locations outside the checkout. The output directory must be new.

```sh
python3 -m pip install reportlab pypdfium2 Pillow
python3 Figure_1.py /private/path/results/survey_estimates.csv /private/path/new-figure
```

The first argument can also be the results directory containing `survey_estimates.csv`. The command writes a vector `Figure_1.pdf` and a 600 dpi `Figure_1.png`. Check the files with the manuscript before use. The drawing limits follow the manuscript axes. Out-of-range inputs are rejected to prevent clipping.

The PDF and PNG were checked using Python 3.12, ReportLab 4.4.10, pypdfium2 5.13.0 and Pillow 13.0.0. The drawing uses the Vera fonts supplied with ReportLab.

### Inputs and interpretation

The script selects the paired estimate, the self-report comparison and the affirmative Q5 comparison by measure name. It reads the saved limits directly and accepts only reported estimates in percentage points. It does not read the omitted provider cells into the plot.

An alternative input is the reviewed `F05_Aggregate.csv` or the private `Figure_1.csv` with columns `label,n,estimate,lower95,upper95`. Labels must match the plotting script. Values and interval limits must retain their original precision.

## Original analysis and earlier figure

[F05.R](F05.R) is the unchanged standalone R analysis. It requires `haven`. Its optional synthetic self-test also uses the R package `survey`. The public version omits private denominator targets. Its audit file retains observed counts. Anyone reproducing the underlying analysis must obtain the authorised SPSS release separately from the [World Bank Microdata Library](https://microdata.worldbank.org/catalog/6410).

To start from an authorised release, the original commands below run the synthetic check and then the analysis. **Skip both commands when working from saved summaries.** Use a new private results directory.

```sh
Rscript --vanilla F05.R --self-test
Rscript --vanilla F05.R --run /private/path/spss /private/path/results
```

[F05_Figure_1.R](F05_Figure_1.R) is retained for earlier editions. It uses the earlier subgroup labels. The Python script above produces the current artwork directly.

## File integrity and privacy

Run `shasum -a 256 -c SHA256SUMS` in the repository to check the tracked source files and README against the [checksum list](SHA256SUMS). The ignore rules allow only the named code and documentation files. Keep private inputs, results, figures, logs, linkage keys and manuscripts outside this repository. No data or estimates are distributed here.
