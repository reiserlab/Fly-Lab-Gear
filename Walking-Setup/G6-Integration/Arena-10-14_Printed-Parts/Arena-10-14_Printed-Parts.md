---
title: Printed Parts for the 10-14 Arena
parent: G6 Arena Integration
permalink: /g6/arena-10-14-printed-parts
nav_order: 6
---

# Printed Parts for the 10-14 Arena

[![Open GitHub folder]({{site.baseurl}}/assets/img/GitHub-Mark-32px.png) → to GitHub project folder](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts){:.ifr}

FDM-printed parts for the [G6 arena]({{site.baseurl}}/g6) in its 10-of-14 configuration (ten panel columns on a 14-slot circle, two rows high): a top ring that ties the panel columns together, a holder that puts a light sensor or a cosine corrector at known positions inside the arena, and clips that hold a Qwiic sensor board on the edge of the arena PCB. All parts print without supports and need at most a few M3 screws.

Unlike the other G6 parts on this site, these are parametric: each folder has a [CadQuery](https://cadquery.readthedocs.io) script (Python) that writes the `.step` and `.stl` files and checks the parts against each other and against the panels. The arena dimensions in the scripts come from the arena PCB design in [LED-Display_G6_Hardware_Arena](https://github.com/reiserlab/LED-Display_G6_Hardware_Arena) (`arena_10-14`).

## Top ring

![Top ring on the arena]({{site.baseurl}}/assets/img/G6-Arena-Integration/Arena-10-14-Printed-Parts/Top-Ring.png){:.ifr .pop}
A minimal ring that drops onto the top edge of the top panel row, with a pocket around each panel's female header. Printed and in use.
{:.clear}

- [`printed_top/printed_top_10-14.stl`]({{site.baseurl}}/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_top/printed_top_10-14.stl) / [`.step`]({{site.baseurl}}/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_top/printed_top_10-14.step), [details](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_top)
- [`printed_top_v3/printed_top_10-14_v3.stl`]({{site.baseurl}}/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_top_v3/printed_top_10-14_v3.stl) and [`printed_top_10-14_v3_flanged.stl`]({{site.baseurl}}/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_top_v3/printed_top_10-14_v3_flanged.stl): looser, guided ring (not printed yet), with or without flanges for support posts, [details](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_top_v3)

## Light-sensor holder

![Sensor holder with the single-panel carriage]({{site.baseurl}}/assets/img/G6-Arena-Integration/Arena-10-14-Printed-Parts/Arena-10-14-Printed-Parts.png){:.ifr .pop}
A bridge ("spider") that sits on the top ring, with a hub on the arena axis. A wand hangs through the hub and is pinned at one of six heights, facing any panel column. One wand takes an Adafruit STEMMA QT / Qwiic sensor board (press fit), another clamps an Ocean Optics CC-3 cosine corrector. A sliding carriage and a ring mount put the same wands in front of a single panel.
{:.clear}

- Files and assembly: [`printed_sensor_holder/`](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_sensor_holder)
- The top ring and both wands are printed and fit; the sensor board press fit varies a little from board to board. The spider, the carriage and the ring mount have not been printed yet.

## Qwiic board clips

![Qwiic clip on the arena PCB edge]({{site.baseurl}}/assets/img/G6-Arena-Integration/Arena-10-14-Printed-Parts/Qwiic-Clip.png){:.ifr .pop}
One-piece clips that grip the edge of the 1.6 mm arena PCB and hold a Qwiic sensor board in a slide-in channel, either beside the PCB or over it.
{:.clear}

- Files: [`printed_qwiic_clip/`](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_qwiic_clip)
- Printed and tested: the clips grip the arena PCB and the spring latch holds the board in place.

## Print plates

[`printed_plates/`](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_plates) has the parts arranged on 256 × 256 mm plates as plain `.3mf` files (open in Bambu Studio or another slicer). [`printed_test_coupons/`](https://github.com/reiserlab/Fly-Lab-Gear/tree/main/Walking-Setup/G6-Integration/Arena-10-14_Printed-Parts/printed_test_coupons) has small cut-outs of the critical fits for a quick test print.
