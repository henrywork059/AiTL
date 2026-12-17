# Historical analytics display

The frontend reads the existing bounded occupancy, tracked-flow and signal-rule histories. It creates no video recording, database or new controller. The selected source, junction and provenance form one scope. Older records without attribution remain under Unknown source or Unassigned junction. They cannot be assigned to a physical junction from their position on the map.

## Interpretation

| Display | Source and units |
| --- | --- |
| Traffic passages | `line_crossing` events per source and configured line. Each track can be counted once per line in the existing session. This is not a network-wide unique-person count. |
| Occupancy | Recorded presence samples, in objects per sample. Summing samples does not produce throughput. |
| Efficiency | A completed `region_exit` for a person in a `pedestrian_waiting` region with a recorded nonnegative dwell duration. Mean and nearest-rank percentiles use the individual completed visits in milliseconds. |
| Intelligence | Stored signal-rule events and their supplied details. Event category is the recorded event type. Strategy or profile filters apply only when those fields exist in the record. |
| Reliability | Recorded incident, recovery, reset, fallback, safety or hold events. Availability and elapsed fallback coverage remain unavailable without a denominator. |

Time bins use epoch-minute boundaries and are displayed in the browser's local timezone. Custom intervals query retained records within API limits. The UI reports the request bounds, and filtered CSV exports use the same selected records as the displayed charts. The original server CSV and clear operations remain available in Measurement tools.

Physical tracking is not qualified as a complete passage or wait measurement. Lost tracks and incomplete visits are excluded, and coverage and vehicle delay remain unavailable. The existing controller history may lack source, junction, strategy and outcome fields. Do not infer them. No historical total proves physical signal execution. Research simulation records remain in Research Lab and Evidence.

New occupancy samples include schema version 1, the observed session/source/mode generations and the recorded policy mode and profile when available. New flow records carry schema version 1. The view keeps differing generation tuples separate. Legacy or unattributed controller events cannot be joined to a known session. Strategy filtering excludes records without a recorded strategy. Existing server exports remain compatible.
