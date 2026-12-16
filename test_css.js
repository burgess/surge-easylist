const vm = require('node:vm'), fs = require('node:fs'), assert = require('node:assert/strict');
const code = new vm.Script(fs.readFileSync('cosmetic.js','utf8'));
const html = '<html><head><title>Test</title></head><body><div class="ad-container">ad</div><main>article</main></body></html>';
function run(input, mime) {
  let output;
  code.runInNewContext({$request:{url:'https://www.example.org/'},$response:{headers:{'Content-Type':mime},body:input},$done:r=>output=r.body});
  return output;
}
const result = run(html,'text/html; charset=utf-8');
assert.ok(result.includes('<style data-easylist-hide>') && result.includes('.ad-container,'));
assert.ok(result.endsWith(html.slice(html.indexOf('</head>'))));
assert.equal(run(result,'text/html'),undefined);
assert.equal(run(html,'application/json'),undefined);
assert.equal(run(html,'text/html; charset=gbk'),undefined);
const context = {};
vm.runInNewContext(fs.readFileSync('inject.js','utf8'),context);
const data = {'':{hide:['.ad','.content']},'example.org':{hide:['.banner'],except:['.content']}};
const render = ()=>context.cosmetic('https://www.example.org/',{'content-type':'text/html'},html,data);
assert.ok(render().includes(':is(.banner,.ad)'));
data['example.org'].skip=['generichide'];
assert.ok(render().includes(':is(.banner)'));
data['example.org'].skip=['elemhide'];
assert.equal(render(),undefined);
console.log('CSS checks passed. HTML bytes:', Buffer.byteLength(result));

for (const selector of ['.ad-item', '[data-ssp-slot-id]', '[data-legacy-ad-icons]', '.adspop']) {
  assert.ok(result.includes(selector));
}
const mod = fs.readFileSync('EasyList.sgmodule','utf8');
assert.ok(mod.includes('#!arguments=extra_mitm:off.invalid'));
assert.equal((mod.match(/type=http-response/g)||[]).length,1);
assert.ok(mod.includes('{{{extra_mitm}}}'));
const cfg={video:{url:"https://cdn.example.org/main?a=1&b=2",urls:['HD','SD']},pre_ads:[{url:'pre'}],pause_ads:[{}],post_ads:[{}],ssp_ads:{pre_portrait:{},pre_landscape:{},post_landscape:{},post_portrait:{},pause:{},other:7}};
const make=c=>"<div class='player' data-config='"+JSON.stringify(c)+"'></div>";
const page=html.replace('</body>',make(cfg)+'</body>');
const stripped=run(page,'text/html');
const config=JSON.parse(stripped.match(/data-config='([^']+)'/)[1].replace(/&amp;/g,'&'));
assert.deepEqual(config,{video:cfg.video,pre_ads:[],post_ads:[],pause_ads:[],ssp_ads:{other:7}});
const escaped=make(cfg).replaceAll('"','&quot;').replaceAll("'",'"');
assert.ok(context.stripPlayerAds(escaped).includes('&quot;pre_ads&quot;:[]'));
for(const original of [make({...cfg,live:true}),make({pre_ads:[1]}),make({video:{url:'movie'}}),
  "<div data-config='broken pre_ads'>",'<script>'+make(cfg)+'</script>','<!--'+make(cfg)+'-->']) {
  assert.equal(context.stripPlayerAds(original),original);
}
assert.equal(context.stripPlayerAds(stripped),stripped);
assert.equal(run(page,'application/json'),undefined);
console.log('Player checks passed');
