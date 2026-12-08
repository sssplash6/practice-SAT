/* ============================================================================
   SAT Freshman -- the Explain hand (beta): the photo hand from the October explainer video
   (tools/explainer/hand.png, keyed), cut a little below the wrist with the cut faded out, as
   web/assets/hand.webp (480 x 759, the marker tip at its top-left pixel).

   InkHand.make({size}) -> <img>, `size` its rendered width in px (default 300); el.tip is the
   marker tip inside it at that size: place it with translate(px - tip.x, py - tip.y).
   InkHand.ready resolves once the picture is decoded, so it never pops in half-drawn.
   ========================================================================== */
(() => {
  'use strict';
  const W = 480, H = 759, TIP = { x: 1, y: 1 };
  const src = ((document.currentScript && document.currentScript.src) || '/assets/hand.js').replace(/[^/]*$/, '') + 'hand.webp';
  const first = new Image();
  first.src = src;
  function make({ size = 300 } = {}) {
    const k = size / W;
    const el = new Image(Math.round(size), Math.round(H * k));
    el.src = src;
    el.alt = '';
    el.draggable = false;
    el.setAttribute('aria-hidden', 'true');
    el.tip = { x: TIP.x * k, y: TIP.y * k };
    return el;
  }
  window.InkHand = { make, tip: make().tip, ready: first.decode().catch(() => {}) };
})();
