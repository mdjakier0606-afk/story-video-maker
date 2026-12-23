// extra.js - the clay money bank (matir bank), whole and broken
const clayBank = () => { oval(0, -62, 58, 56, '#c4743f'); oval(0, -118, 22, 10, '#a95f31', 3.4); box(-16, -104, 32, 8, 3, '#3a2c3f', 0); oval(-20, -78, 14, 20, light('#c4743f', .3), 0); curve(-40, -40, 0, -26, 40, -40, '#9a532b', 3); };
PROPS.clayBank = (o, t) => o.broken
  ? (poly([[-70, 0], [-40, -38], [-10, -6]], '#c4743f'), poly([[10, 0], [34, -46], [62, -4]], '#b8693a'), poly([[-24, 2], [0, -26], [22, 2]], '#a95f31'),
     [[-50, -6], [-30, 4], [40, 6], [70, -2], [0, 8]].forEach(([x, y]) => oval(x, y, 15, 7, '#f2c14e', 3)))
  : clayBank();
ITEMS.clayBank = (o, t) => at(10, 40, .75, clayBank);
