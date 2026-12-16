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
// Only JSON data-config attributes on media containers. Never execute page code.
function stripPlayerAds(html) {
  if (!html.includes('data-config') || !/pre_ads|post_ads|pause_ads|ssp_ads/.test(html)) return html;
  const tags = /<!--[\s\S]*?-->|<(script|style|textarea|title)\b[^>]*>[\s\S]*?<\/\1\s*>|<(?:div|video|section|figure|d-player)\b(?:[^"'<>]|"[^"]*"|'[^']*')*>/gi;
  return html.replace(tags, (tag, raw) => {
    if (raw || tag.startsWith('<!--') || !tag.includes('data-config')) return tag;
    return tag.replace(/(\sdata-config\s*=\s*)("[^"]*"|'[^']*')|"[^"]*"|'[^']*'/gi, (attr, key, quoted) => {
      if (!key) return attr;
      try {
        const entities = {quot:'"',amp:'&',lt:'<',gt:'>',apos:"'",'#39':"'",'#34':'"','#x22':'"','#x27':"'"};
        const text = quoted.slice(1,-1).replace(/&(quot|amp|lt|gt|apos|#39|#34|#x22|#x27);/gi,(_,k)=>entities[k.toLowerCase()]);
        const conf = JSON.parse(text);
        if (!conf || conf.live || !conf.video ||
            !(typeof conf.video.url === 'string' && conf.video.url || Array.isArray(conf.video.urls) && conf.video.urls.length)) return attr;
        let changed = false;
        for (const field of ['pre_ads','post_ads','pause_ads']) {
          if (Array.isArray(conf[field]) && conf[field].length) {
            conf[field] = [];
            changed = true;
          }
        }
        const slots = conf.ssp_ads;
        if (slots && typeof slots === 'object' && !Array.isArray(slots)) {
          for (const k of ['pre_portrait','pre_landscape','post_portrait','post_landscape','pause']) {
            if (Object.prototype.hasOwnProperty.call(slots,k)) {
              delete slots[k];
              changed = true;
            }
          }
        }
        if (!changed) return attr;
        const q = quoted[0];
        const value = JSON.stringify(conf).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
          .replace(q === "'" ? /'/g : /"/g, q === "'" ? '&#39;' : '&quot;');
        return key + q + value + q;
      } catch (_) { return attr; }
    });
  });
}

if (typeof $done === 'function') {
  let result = {};
  try {
    const html = $response.body, headers = $response.headers;
    const mime = headers[Object.keys(headers).find(k => k.toLowerCase() === 'content-type')] || '';
    if (typeof html === 'string' && /^text\/html(?:\s*;|$)/i.test(mime) &&
        (!/charset\s*=/i.test(mime) || /charset\s*=\s*["']?utf-8\b/i.test(mime))) {
      const body = stripPlayerAds(html);
      if (body !== html) result = {body};
      const styled = cosmetic($request.url, headers, body, /*DATA*/{});
      if (styled) result = {body:styled};
    }
  } catch (_) {}
  $done(result);
}
