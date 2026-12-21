import benchmark from '../results/pipes/scores.json' with { type: 'json' };

// Keep prediction-level records in the repository, ship only the displayed aggregates.
function summary({detected,leaks,false_alarms,controls,balanced_accuracy}){
  return {detected,leaks,false_alarms,controls,balanced_accuracy};
}
export const pipes={
  scenarios:benchmark.scenarios,
  channels:benchmark.channels,
  tests:['demand','layout','both'].map(split=>summary(benchmark.splits[split].nearest)),
  local:summary(benchmark.local.H),
  shift:summary(benchmark.calibration.shift)
};
