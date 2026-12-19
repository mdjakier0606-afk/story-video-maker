# vendor

Local copies so the stage works offline, with no npm and no build step.

| file | package | version | license |
|---|---|---|---|
| p5.min.js | p5 | 2.4.0 | LGPL-2.1 (LICENSE.p5.txt) |
| p5.brush.js | p5.brush (UMD browser build, noise library bundled in) | 3.3.2 | MIT (LICENSE.p5.brush.md) |

p5.brush 3.x needs p5 2.x and a WEBGL canvas. Load order:

```html
<meta charset="utf-8">
<script src="vendor/p5.min.js"></script>
<script src="vendor/p5.brush.js"></script>
```

They are not loaded by stage.html yet: the engine draws with plain canvas 2D.
