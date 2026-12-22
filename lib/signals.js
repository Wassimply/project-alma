import stability from '../results/groundwater/duration/stability.json' with { type: 'json' };
import audit from '../results/groundwater/duration/audit.json' with { type: 'json' };
import flowTest from '../results/groundwater/duration/holdout.json' with { type: 'json' };

export const signalMetrics = [
  stability.median_relative_drop,
  audit.combined['1740'].concordance,
  flowTest.scores.combined.depth_250.concordance,
];
