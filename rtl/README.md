# rtl

Verilog sources. They are vendored from
[sg13g2-sar-adc](https://github.com/2AMLogic/sg13g2-sar-adc) at the commit in
[`reuse.lock.json`](../reuse.lock.json). Do not edit them here: file the change
on the sibling and move the pin.

| Path | What it is |
|---|---|
| `sar_ctrl.v` | The SAR controller (10 bit): sample phase, one trial per bit MSB first, `valid`/`ready` handshake |
| `models/comparator_ideal.v` | **Simulation only** stand-in. Not a comparator design; synthesis must not read `rtl/models/` |

At this pin a conversion takes 13 clocks back to back, with a one-clock sample
phase. [DR-0002](../spec/decision-records/DR-0002-conversion-schedule-and-switching.md)
(proposed) asks for 16 with four sample clocks, which needs
[sg13g2-sar-adc#36](https://github.com/2AMLogic/sg13g2-sar-adc/issues/36).
