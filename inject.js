// Generated from the lists in sources.json. No network requests or logging.
function cosmetic(url, headers, html, data) {
  const type = Object.keys(headers).find(k => k.toLowerCase() === 'content-type');
  const mime = headers[type] || '';
  if (!/^text\/html(?:\s*;|$)/i.test(mime) || /charset\s*=/i.test(mime) && !/charset\s*=\s*["']?utf-8\b/i.test(mime)) return;
  if (!html || html.includes('data-easylist-hide') || !/<head[\s>]/i.test(html) || !/<\/head\s*>/i.test(html)) return;
  const match = /^https?:\/\/([a-z0-9.-]+)(?::\d+)?\//i.exec(url);
  if (!match) return;
  const labels = match[1].toLowerCase().split('.');
  const hide = new Set(), except = new Set(), skip = new Set();
  function add(key, generic) {
    const rule = data[key];
    if (!rule) return;
    if (!generic || !skip.has('generichide')) (rule.hide || []).forEach(v => hide.add(v));
    (rule.except || []).forEach(v => except.add(v));
    (rule.skip || []).forEach(v => skip.add(v));
  }
  while (labels.length > 1) { add(labels.join('.'), false); labels.shift(); }
  if (skip.has('elemhide')) return;
  add('', true);
  const selectors = Array.from(hide).filter(s => !except.has(s));
  if (!selectors.length) return;
  let css = '';
  for (let i=0; i<selectors.length; i+=64) {
    css += ':is(' + selectors.slice(i,i+64).join(',') + '){display:none!important}\n';
  }
  return html.replace(/<\/head\s*>/i, end => '<style data-easylist-hide>'+css+'</style>'+end);
}
if (typeof $done === 'function') {
  let result = {};
  try {
    const body = cosmetic($request.url, $response.headers, $response.body, /*DATA*/{});
    if (body) {
      const checking = /[?&]elcheck=3(?:&|$)/.test($request.url);
      result = {body: checking ? body.replace(/<body\b[^>]*>/i, tag => tag+'<style>el-check-s{position:fixed!important;top:12px!important;left:72px!important;z-index:2147483647!important;background:gold!important;color:black!important;padding:6px!important;font-size:16px!important;pointer-events:none}</style><el-check-s>EL-S</el-check-s>') : body};
    }
  } catch (_) {}
  $done(result);
}
