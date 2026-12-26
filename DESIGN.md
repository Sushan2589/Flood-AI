# A river field journal

Browser study using Chromium, desktop at 1320 × 800, one wheel movement and a 390 px layout check. These are visual observations, not measured transition timings. No third-party site assets or source code are used.

| Reference | Observation and decision |
|---|---|
| [Kigo Studio](https://kigo.studio/) | A plant crosses the hero while the type occupies open paper. The next section changes scale sharply. Anchor our mountain and Nepalese rhododendrons to the right, leave sky for a large serif and change the crop on phones. |
| [Into the Amazon, Gladeye](https://www.gladeye.com/work/into-the-amazon) · [CSSDA award](https://www.cssdesignawards.com/sites/into-the-amazon/47248) | The studio case study moves from a sweeping mountain title into quiet black editorial space. Use distinct chapter pacing. The original NatGeo interactive URL returned 404, so only the case study informed this decision. |
| [Earth](https://earth.nullschool.net/) | An edge-to-edge vector field uses movement to show direction. Wheel zoom changes geographic scale. Prioritize a large map, with explicit zoom so a reader can still scroll. |
| [WaterwayMap](https://waterwaymap.org/) | Blue and pale land keep rivers readable with controls at the edges. Preserve a flat geographic fallback and distinguish model points from channels. |
| [NASA Earth](https://science.nasa.gov/earth/) | An asymmetrical planet crop gives way to a white reading surface. Alternate image and copy, preserve the article order at narrow widths. |
| [National Geographic](https://www.nationalgeographic.com/) | Black gutters, documentary imagery and a restrained accent support a dense story index. Use one large documentary frame with its own caption in Mission. |
| [Globe.GL](https://globe.gl/) | Each demonstration isolates a single geographic encoding. Use a dedicated elevation mesh with optional height exaggeration and no decorative data particles. |
| [Three.js Journey](https://threejs-journey.com/) | Short headings precede learning steps which collapse vertically on mobile. Reveal the actual six model outputs inside the explanation. |
| [Bruno Simon](https://bruno-simon.com/) · [CSSDA](https://www.cssdesignawards.com/woty/bruno-simon-portfolio/36090/) | The WebGL intro waited on a full-screen loading scene on this test machine. Keep our navigation and map alternative available immediately. Only the entry scene was reliable here. |

## Page plan

1. Home follows water from a painted headwater to the populated valley. Animate a narrow current along the illustrated channel. Use a recurring river mark, deep green ink, warm paper and red flower accents.
2. Monitoring opens a relief map with basin controls, model locations and environmental readings. Lazy-load Three.js for orbitable terrain. Keep the same map coordinates in both views.
3. Forecast compares the model to persistence with a time axis, uncertain range and explicit cutoff.
4. Intelligence follows an input day through feature engineering and six inspectable model contributions to Ridge.
5. Warnings leads with official resources. Research levels and change flags remain secondary.
6. Mission pairs documentary photography with the validation gap and credits.

Use native navigation, short fades of 200–500 ms, no scroll trapping, keyboard controls and reduced motion. Keep the original Streamlit workspace independent. The alternate branch found was ui/himalayan-redesign. Its committed web data service used fictional readings. Only the national comparison was recovered into the existing dashboard. The uncommitted branch work was preserved in a separate worktree.
