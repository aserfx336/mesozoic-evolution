/* Mesozoic Evolution - Core Event Bus & Module Registry
 * Loaded before game.js; zero external dependencies.
 */
(function (root) {
  'use strict';

  function createBus() {
    var map = Object.create(null);

    function listFor(event, create) {
      if (typeof event !== 'string' || !event) return null;
      if (!map[event]) {
        if (!create) return null;
        map[event] = [];
      }
      return map[event];
    }

    function on(event, fn) {
      if (typeof event !== 'string' || !event || typeof fn !== 'function') {
        return function () {};
      }
      var list = listFor(event, true);
      list.push(fn);
      return function unsubscribe() {
        off(event, fn);
      };
    }

    function off(event, fn) {
      if (typeof event !== 'string' || !event) return;
      var list = listFor(event, false);
      if (!list) return;
      if (typeof fn !== 'function') {
        delete map[event];
        return;
      }
      for (var i = list.length - 1; i >= 0; i--) {
        var cur = list[i];
        if (cur === fn || (cur && cur._mesoOrig === fn)) {
          list.splice(i, 1);
        }
      }
      if (!list.length) delete map[event];
    }

    function once(event, fn) {
      if (typeof event !== 'string' || !event || typeof fn !== 'function') {
        return function () {};
      }
      function wrapped(payload, evName) {
        off(event, wrapped);
        fn(payload, evName);
      }
      wrapped._mesoOrig = fn;
      return on(event, wrapped);
    }

    function invoke(list, payload, evName) {
      var count = 0;
      var snap = list.slice();
      for (var i = 0; i < snap.length; i++) {
        try {
          snap[i](payload, evName);
          count++;
        } catch (err) {
          if (typeof console !== 'undefined' && console.error) {
            console.error('[MESO_BUS] listener error on "' + evName + '":', err);
          }
        }
      }
      return count;
    }

    function emit(event, payload) {
      if (typeof event !== 'string' || !event) return 0;
      var count = 0;
      var list = listFor(event, false);
      if (list && list.length) count += invoke(list, payload, event);
      if (event !== '*') {
        var wild = listFor('*', false);
        if (wild && wild.length) count += invoke(wild, payload, event);
      }
      return count;
    }

    function listeners(event) {
      var list = listFor(event, false);
      return list ? list.slice() : [];
    }

    function clear(event) {
      if (typeof event === 'string' && event) {
        delete map[event];
      } else {
        map = Object.create(null);
      }
    }

    return {
      on: on,
      off: off,
      once: once,
      emit: emit,
      listeners: listeners,
      clear: clear
    };
  }

  function createModuleRegistry(bus) {
    var mods = Object.create(null);
    var order = [];

    function register(name, api) {
      if (typeof name !== 'string' || !name.trim()) {
        throw new TypeError('[MESO_MODULES] module name must be a non-empty string');
      }
      var key = name.trim();
      var exists = Object.prototype.hasOwnProperty.call(mods, key);
      mods[key] = api === undefined ? {} : api;
      if (!exists) order.push(key);
      if (bus && typeof bus.emit === 'function') {
        bus.emit('module:register', { name: key, api: mods[key] });
      }
      return mods[key];
    }

    function get(name) {
      if (typeof name !== 'string') return undefined;
      return Object.prototype.hasOwnProperty.call(mods, name) ? mods[name] : undefined;
    }

    function has(name) {
      return typeof name === 'string' && Object.prototype.hasOwnProperty.call(mods, name);
    }

    function list() {
      return order.slice();
    }

    return {
      register: register,
      get: get,
      has: has,
      list: list
    };
  }

  if (!root.MESO_BUS) {
    root.MESO_BUS = createBus();
  }
  if (!root.MESO_MODULES) {
    root.MESO_MODULES = createModuleRegistry(root.MESO_BUS);
  }
})(typeof window !== 'undefined' ? window : globalThis);
