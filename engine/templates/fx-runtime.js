/* Effect Cloner runtime. Loaded once per composition, after GSAP and before any effect fragment.
 *
 * Every effect fragment registers itself with:
 *   FX.effect(uid, at, params, function build(tl, P, U) { ... });
 * tl  a GSAP timeline whose 0 is the effect's start (it is added to the main timeline at `at`)
 * P   the effect's params (defaults from effect.json, overridden per placement)
 * U   helpers: U.$('part') -> element #<uid>-part, U.f(n) -> n frames in seconds, U.W / U.H frame size,
 *     U.px(frac, 'w'|'h') -> pixels, U.fps
 * The last script in the composition calls FX.done(), which registers the main timeline for HyperFrames.
 */
(function () {
  var root = document.getElementById('root');
  var W = +root.getAttribute('data-width'), H = +root.getAttribute('data-height');
  var fps = +(root.getAttribute('data-fps') || 30);
  var main = gsap.timeline({ paused: true });
  window.FX = {
    W: W, H: H, fps: fps, main: main,
    effect: function (uid, at, params, build) {
      var tl = gsap.timeline();
      var U = {
        uid: uid, W: W, H: H, fps: fps,
        f: function (n) { return n / fps; },
        $: function (part) { return document.getElementById(uid + '-' + part); },
        all: function (sel) { return document.querySelectorAll('[data-fx="' + uid + '"] ' + sel); },
        px: function (v, axis) { return v * (axis === 'h' ? H : W); }
      };
      build(tl, params, U);
      main.add(tl, at);
    },
    done: function () {
      window.__timelines = window.__timelines || {};
      window.__timelines.main = main;
    }
  };
})();
