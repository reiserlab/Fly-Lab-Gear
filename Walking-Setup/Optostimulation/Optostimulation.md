---
title: Optostimulation
parent: G6 Arena Integration
permalink: /g6/optostimulation
nav_order: 3
---

# Optostimulation

[![Open GitHub folder]({{site.baseurl}}/assets/img/GitHub-Mark-32px.png) → to GitHub project folder](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/Optostimulation){:.ifr}

To deliver optogenetic stimulation to the walking fly, we added a light that can be aimed at the animal from above. The mount is a small rail system built from FDM-printed parts that attaches directly to the top G6 PCB, so the stimulation light is positioned relative to the fly and the rest of the [G6 arena]({{site.baseurl}}/g6) hardware. A carriage slides along the rail to set the position, and a light-guide holder aims the beam at the fly.

![Optostimulation rail]({{site.baseurl}}/assets/img/G6-Arena-Integration/Optostimulation/Optostimulation.jpg){:.ifr .pop}
The light source is a Cree XLamp XP-E2 high-power LED on a star board, focused with a Carclo 20 mm tight-spot lens and driven at constant current by a LEDsupply BuckPuck driver. The printed rail holder, slider, and light guide let us aim this optic at the fly and lock it in place using thumb screws. See the [bill of materials]({{site.baseurl}}/g6) for the full electronics list.
{:.clear}

## Driver board for LED and heater (draft)

![Driver board v4.2 draft, top side]({{site.baseurl}}/Walking-Setup/Optostimulation/Optostim-Driver/Optostim-Driver-v4.2/assets/Optostim-Driver-v4.2-top.png){:.ifr .pop}
We are designing a small board that drives the stimulation LED and the arena heater from one USB-C charger, to replace the loose BuckPuck wiring and the 12 V electrical box. It sits near the arena in a printed enclosure and connects to the G6 arena with two BNC cables. **The board is a draft: it has not been fabricated or bench tested.** The lamp described above is the one in use today.
{:.clear}

The current revision is v4.2-draft in [`Optostim-Driver/Optostim-Driver-v4.2/`](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/Optostimulation/Optostim-Driver/Optostim-Driver-v4.2). The [design explainer]({{site.baseurl}}/Walking-Setup/Optostimulation/Optostim-Driver/explainer/index.html) walks through the circuit, the design review, the bench tests and the cost estimate.

| | |
|---|---|
| Board | 46 × 53.5 mm, 2 layers, surface-mount parts on the bottom for JLCPCB assembly; through-hole parts are hand-soldered |
| Power | USB-C PD at 9 V, from a charger that offers 9 V at 2 A or more. An undervoltage lockout keeps both outputs off until the supply is above about 7.6 V |
| LED output | LEDSupply BuckPuck 3021-D-E-700 constant-current driver, 700 mA, for a 660 nm LED Engin LZ1-10R202-0000 star |
| LED IN (BNC) | Analog 0–5 V or 5 V PWM. 0 V or no cable = off; about 3.4 V and up = full current |
| Heater output | Switches the 9 V supply to a resistive heater. A ring of about 10 Ω draws about 0.9 A (8 W) |
| HEATER IN (BNC) | 5 V PWM. 5 V = on; 0 V or no cable = off |
| Switches | Power, LED and Heater slide switches on the board edge |

The board has no temperature sensor and no temperature limit: the heater loop closes on the arena side. Calibration of light output against control voltage is also done on the arena side.

Open before boards are ordered:

- Bench tests with a real BuckPuck and LED: the LED stays dark through power-up and brownout, the input stage behaves as calculated, and PWM pulses are reproduced well enough.
- Dry fit of a Molex 0731000105 BNC jack on a 1:1 print. Its footprint is drawn from the Molex drawing and has not been checked against a real part.
- Heater temperature at 100 percent duty.

| Folder in `Optostim-Driver/` | Content |
|------|-----------|
| `Optostim-Driver-v4.2/` | Current draft: KiCad project, renders and schematic PDF in `assets/`, JLCPCB files in `production/`, generator scripts in `gen/` |
| `Optostim-Driver-v4-bnc/`, `Optostim-Driver-v3-heater/`, `Optostim-Driver-v2-usbc/`, `Optostim-Driver-v1/` | Earlier drafts, kept for reference |
| `libraries/` | Symbol and footprints for the BuckPuck and the Molex BNC jack |
| `explainer/` | Design explainer page |

## Production files

Each part is printed on an FDM printer and provided as an `.stl` for printing and an `.stp` (STEP) for editing; there is no FreeCAD source ([file types]({{site.baseurl}}/file-types)).

| File | Component |
|------|-----------|
| [`production/optostim-light-rail-holder.stl`]({{site.baseurl}}/Walking-Setup/Optostimulation/production/optostim-light-rail-holder.stl) / [`.stp`]({{site.baseurl}}/Walking-Setup/Optostimulation/production/optostim-light-rail-holder.stp) | Mounts the rail to the PCB |
| [`production/90Deg-Rail-Slider.stl`]({{site.baseurl}}/Walking-Setup/Optostimulation/production/90Deg-Rail-Slider.stl) / [`.stp`]({{site.baseurl}}/Walking-Setup/Optostimulation/production/90Deg-Rail-Slider.stp) | Right-angle carriage that slides along the rail |
| [`production/optostim-light-guide.stl`]({{site.baseurl}}/Walking-Setup/Optostimulation/production/optostim-light-guide.stl) / [`.stp`]({{site.baseurl}}/Walking-Setup/Optostimulation/production/optostim-light-guide.stp) | Holds and aims the LED optic / light guide |

## Bill of Materials

<table>
  <tr>
    <th width="10%">Quantity</th>
    <th width="50%">Name + Description</th>
    <th width="20%">Vendor</th>
    <th width="20%">Note</th>
  </tr>
  {% assign g6_bom_rows = site.data["G6-Integration-Bill-of-Materials"] | where: "Subassembly", "Optostim" %}
  {% for row in g6_bom_rows %}
  <tr>
    <td>{{row['Qty'] | strip }}</td>
    {% assign url_component = row['Link to Component Page'] %}
    <td>{% if url_component != nil %}<a href="{{ url_component | strip }}"> {% endif %}
    <strong>{{ row['Part Name'] }}</strong>
    {% if url_component != nil %}</a>{% endif %}
    {% if row['Description'] != nil %}<br/>{{ row['Description'] }} {% endif %}
    </td>
    {% assign url_shop = row['Link'] %}
    <td><a href="{{ url_shop | strip }}">{{ url_shop | remove: 'http://' | remove: 'https://' | remove_first: 'www.' | split: '/' | first | capitalize }}</a></td>
    <td>{{ row['Note'] }}</td>
  </tr>
  {% endfor %}
</table>