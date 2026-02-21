/* JS Bridge Plugin for Zotero 7+
 *
 * Zotero 내장 HTTP 서버(port 23119)에 엔드포인트를 등록하여
 * 외부에서 JavaScript 코드를 실행할 수 있게 한다.
 *
 * 엔드포인트:
 *   GET  /js-bridge/ping     — 상태 확인 (인증 불필요)
 *   POST /js-bridge/execute  — JS 실행 (Bearer token 인증 필요)
 *
 * 인증 토큰 설정:
 *   Zotero > Settings > Advanced > Config Editor
 *   extensions.zotero.js-bridge.token = "your-secret-token"
 */

var pluginVersion;

function install() {}
function uninstall() {}

async function startup({ id, version, rootURI }) {
  pluginVersion = version;

  // /js-bridge/ping — 상태 확인
  var Ping = function () {};
  Ping.prototype = {
    supportedMethods: ["GET"],
    supportedDataTypes: [],
    init: function (options) {
      return [200, "application/json", JSON.stringify({
        status: "ok",
        plugin: "js-bridge",
        version: pluginVersion,
        zotero: Zotero.version,
      })];
    },
  };
  Zotero.Server.Endpoints["/js-bridge/ping"] = Ping;

  // /js-bridge/execute — JS 코드 실행
  var Execute = function () {};
  Execute.prototype = {
    supportedMethods: ["POST"],
    supportedDataTypes: ["text/plain", "application/javascript"],
    init: async function (options) {
      // 인증 확인 (여러 방식으로 시도)
      var token;
      try {
        token = Services.prefs.getStringPref("extensions.zotero.js-bridge.token", "");
      } catch (e1) {
        try {
          token = Zotero.Prefs.get("js-bridge.token", true);
        } catch (e2) {
          token = null;
        }
      }
      if (!token) {
        return [500, "application/json", JSON.stringify({
          error: "Token not configured. Set extensions.zotero.js-bridge.token in Config Editor.",
        })];
      }

      var authHeader = (options.headers && options.headers.Authorization) || "";
      var providedToken = authHeader.replace(/^Bearer\s+/i, "");
      if (providedToken !== token) {
        return [403, "application/json", JSON.stringify({
          error: "Invalid or missing Authorization token.",
        })];
      }

      // JS 코드 실행
      var code = options.data;
      if (!code) {
        return [400, "application/json", JSON.stringify({
          error: "No code provided in request body.",
        })];
      }

      try {
        var AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
        var fn = new AsyncFunction(code);
        var result = await fn();
        return [200, "application/json", JSON.stringify({
          status: "ok",
          result: result !== undefined ? String(result) : null,
        })];
      } catch (e) {
        return [500, "application/json", JSON.stringify({
          error: e.message,
          stack: e.stack,
        })];
      }
    },
  };
  Zotero.Server.Endpoints["/js-bridge/execute"] = Execute;

  Zotero.debug("JS Bridge: endpoints registered");
}

function shutdown() {
  delete Zotero.Server.Endpoints["/js-bridge/ping"];
  delete Zotero.Server.Endpoints["/js-bridge/execute"];
  Zotero.debug("JS Bridge: endpoints unregistered");
}
