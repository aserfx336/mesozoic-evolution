/* Mesozoic Evolution - Pluggable AI Provider Hook
 * Default behavior is 100% vanilla passthrough (delegates directly to fallbackFn).
 * Designed as a clean seam for future ecological/AI redesign without changing game.js.
 *
 * Provider Contract:
 *   provider = {
 *     evaluateBranchTarget?(ctx, fallbackFn) -> targetResult,
 *     chooseDivergence?(ctx, fallbackFn)     -> divergenceResult,
 *     stepCompetitors?(ctx, fallbackFn)      -> void | result
 *   }
 *
 * Error isolation:
 *   If a provider throws, MESO_AI logs the error and transparently falls back to fallbackFn(ctx).
 *   If no provider is set (or the method is omitted on the provider), fallbackFn(ctx) runs directly.
 */
(function (root) {
  'use strict';

  function noop() {}

  function createAIHook() {
    var provider = null;

    function setProvider(p) {
      if (p !== null && p !== undefined && typeof p !== 'object') {
        throw new TypeError('[MESO_AI] provider must be an object or null');
      }
      provider = p || null;
      if (root.MESO_BUS && typeof root.MESO_BUS.emit === 'function') {
        root.MESO_BUS.emit('ai:providerChange', { provider: provider });
      }
      return provider;
    }

    function getProvider() {
      return provider;
    }

    function invoke(method, ctx, fallbackFn) {
      var fb = typeof fallbackFn === 'function' ? fallbackFn : noop;
      if (!provider || typeof provider[method] !== 'function') {
        return fb(ctx);
      }
      try {
        return provider[method](ctx, fb);
      } catch (err) {
        if (typeof console !== 'undefined' && console.error) {
          console.error('[MESO_AI] provider.' + method + ' threw; falling back to vanilla:', err);
        }
        return fb(ctx);
      }
    }

    function evaluateBranchTarget(ctx, fallbackFn) {
      return invoke('evaluateBranchTarget', ctx, fallbackFn);
    }

    function chooseDivergence(ctx, fallbackFn) {
      return invoke('chooseDivergence', ctx, fallbackFn);
    }

    function stepCompetitors(ctx, fallbackFn) {
      return invoke('stepCompetitors', ctx, fallbackFn);
    }

    return {
      setProvider: setProvider,
      getProvider: getProvider,
      evaluateBranchTarget: evaluateBranchTarget,
      chooseDivergence: chooseDivergence,
      stepCompetitors: stepCompetitors
    };
  }

  if (!root.MESO_AI) {
    root.MESO_AI = createAIHook();
  }
})(typeof window !== 'undefined' ? window : globalThis);
