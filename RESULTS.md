# How well does a straight line predict the next week?

Compare three guesses for next week’s estimated one-rep maximum. Repeat the last value, take the past four weeks’ average, or fit a straight line through the last six weeks and extend it by one week.

Each of four synthetic clients has 12 weeks of squats and bench presses. Start with six weeks, predict the seventh, then advance one week at a time. That produces 48 comparisons. A gap resets the history.

| Method | Average absolute error in lb |
|---|---:|
| Last value | 5.10 |
| Four-week average | 5.65 |
| Six-week linear trend | 3.26 |

The trend had the smallest error on this demo. The data repeats similar patterns across lifts and clients, so these are not 48 independent experiments. Real-world performance is unknown. See predictions.csv for individual calculations.
