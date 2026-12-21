import { readFileSync } from 'node:fs';

const read = name => readFileSync(new URL('../data/' + name, import.meta.url), 'utf8');
export const farm = JSON.parse(read('jendouba.json'));
export const csv = read('history.csv').trim();
const [header, ...lines] = csv.split(/\r?\n/);
const columns = header.split(',');
export const history = lines.map(line => Object.fromEntries(
  line.split(',').map((value, i) => [columns[i], i === 0 ? value : Number(value)])
));

const round = n => Math.round(n * 1000) / 1000;
const sum = (xs, key) => xs.reduce((n, x) => n + x[key], 0);
const pct = (value, ref) => ref > 0 ? round((value / ref - 1) * 100) : null;

// These checks and thresholds describe the bundled exercise, not a production model.
export function examine(field, days) {
  const last = days.at(-1);
  if (days.length < 6 || last.date !== field.date ||
      days.some((d,i) => ![d.water_m3,d.pressure_bar,d.pump_hours,d.rain_mm]
        .every(n => Number.isFinite(n) && n >= 0) ||
        (i && Date.parse(d.date) - Date.parse(days[i - 1].date) !== 86400000))) {
    throw Error('Expected consecutive daily readings ending on the farm date.');
  }
  if (sum(field.zones, 'daily_water_m3') !== last.water_m3 ||
      sum(field.zones, 'area_ha') !== field.area_hectares) {
    throw Error('Reconcile zone totals with the farm meter and area before reporting.');
  }
  const base = days.slice(0, 5);
  const mean = key => sum(base, key) / base.length;
  const a = field.agronomy;
  const etc = round(a.crop_coefficient * field.weather.reference_et_mm_day);
  const volume = round(etc * field.area_hectares * 10);
  const zones = field.zones.map(z => {
    const delta = round(z.ndvi_current - z.ndvi_previous);
    const gap = round(a.field_capacity_vwc_percent - z.soil_moisture_percent);
    const capacity = a.field_capacity_vwc_percent - a.wilting_point_vwc_percent;
    // A single probe cannot establish a root-zone average. Only an illustrative screen.
    const flag = gap < 0 ? 'wet' : delta <= -0.1 && gap >= capacity / 2 ? 'stress' : 'stable';
    return { ...z, delta, flag, gap, depth: round(z.daily_water_m3 / (10 * z.area_ha)),
      storageGap: round(Math.max(0, gap) * 10 * a.root_depth_m) };
  });
  return {
    baseline: round(mean('water_m3')), baselinePressure: round(mean('pressure_bar')),
    change: pct(last.water_m3, mean('water_m3')),
    difference: round(last.water_m3 - mean('water_m3')),
    pressureChange: pct(last.pressure_bar, mean('pressure_bar')),
    steadyHours: days.every(d => d.pump_hours === last.pump_hours),
    flow: last.pump_hours > 0 ? round(last.water_m3 / last.pump_hours) : null,
    baselineFlow: sum(base, 'pump_hours') > 0 ? round(sum(base, 'water_m3') / sum(base, 'pump_hours')) : null,
    etc, volume, gross: round(volume / a.irrigation_efficiency),
    savings: null, zones
  };
}

export const stats = examine(farm, history);
