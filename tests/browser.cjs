const { chromium } = require('playwright');
const fs=require('node:fs');const assert=require('node:assert/strict');
const AxeBuilder=require('@axe-core/playwright').default;
const base=process.env.TEST_ORIGIN||'http://localhost:8000';
const pages=JSON.parse(fs.readFileSync('content/pages.json','utf8'));
const out=process.env.EVIDENCE_DIR||'.test-results';fs.mkdirSync(out,{recursive:true});
(async()=>{
 const binary=require('@sparticuz/chromium').default;
 const browser=await chromium.launch({executablePath:await binary.executablePath(),headless:true,args:binary.args});
 const failures=[],checks=[],errors=[];
 const context=await browser.newContext({viewport:{width:1440,height:1000}});
 const page=await context.newPage();
 page.on('pageerror',e=>errors.push(e.message));
 const templates=['/','/individuals/','/business/','/real-estate/','/services/','/services/iqama-renewal/','/business/employee-transfer/','/branches/','/branches/1/','/branches/2/','/branches/real-estate/','/contact/','/about/','/blog/','/blog/municipal-licence/','/tools/','/tools/vat-calculator/','/privacy/','/properties/'];
 for(const width of [1440,820,390,320]){
  await page.setViewportSize({width,height:width>1000?1000:844});
  for(const lang of ['','/en'])for(const route of templates){
   const url=base+lang+route;const res=await page.goto(url);await page.evaluate(()=>document.fonts.ready);
   const detail=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth+1,broken:[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.src),h1:document.querySelectorAll('h1').length}));
   if(res.status()!==200||detail.overflow||detail.broken.length||detail.h1!==1)failures.push({url,width,...detail,status:res.status()});
   if((width===1440||width===390)&&['/','/services/','/real-estate/','/tools/vat-calculator/'].includes(route))await page.screenshot({path:out+'/after-'+(lang?'en':'ar')+'-'+(route==='/'?'home':route.replaceAll('/','-'))+'-'+width+'.png',fullPage:true});
   checks.push({route:lang+route,width});
  }
 }
 await page.setViewportSize({width:390,height:844});await page.goto(base+'/');
 await page.locator('#menu').click();assert.equal(await page.locator('#menu').getAttribute('aria-expanded'),'true');await page.keyboard.press('Escape');assert.equal(await page.locator('#menu').getAttribute('aria-expanded'),'false');
 await page.locator('#home-q').fill('تجديد إقامة');await page.locator('#home-search button').click();await page.waitForSelector('.result');assert.match(await page.locator('#results').innerText(),/الإقامة|مقيم/);checks.push({journey:'homepage search'});
 const searches=[['تجديد إقامة','الإقامة|مقيم'],['ابي اجدد اقامتي','الإقامة|مقيم'],['كيف اجدد الاقامة','الإقامة|مقيم'],['نقل كفالة','نقل خدمات'],['نقل كفاله','نقل خدمات'],['فتح مؤسسة','سجل تجاري'],['رخصة محل','رخصة تجارية'],['تسجيل موظف','تسجيل مشترك'],['iqama renewal','مقيم|الإقامة'],['register employee','تسجيل مشترك'],['start a business','سجل تجاري'],['shop license','رخصة تجارية']];
 for(const [q,expected]of searches){await page.locator('#q').fill(q);await page.locator('#search-form button[type=submit]').click();const txt=await page.locator('#results').innerText();if(!new RegExp(expected).test(txt))failures.push({search:q,result:txt});checks.push({search:q});}
 await page.locator('#q').fill('zzzznonexistent');await page.locator('#search-form button[type=submit]').click();assert.equal(await page.locator('#empty').isVisible(),true);assert.match(await page.locator('#empty-link').getAttribute('href'),/zzzznonexistent/);await page.locator('#clear-search').click();assert.equal(await page.locator('#empty').isVisible(),false);checks.push({journey:'no results and clear'});
 await page.locator('#q').fill('نقل كفالة');await page.locator('#lang').click();await page.waitForSelector('.result');assert.equal(await page.locator('html').getAttribute('lang'),'en');assert.match(await page.locator('#results').innerText(),/transfer/i);checks.push({journey:'language switch preserves search'});
 await page.goto(base+'/tools/vat-calculator/');await page.locator('[name=price]').fill('١٠٠');await page.locator('button[type=submit]').click();assert.match(await page.locator('.tool-output').innerText(),/115|١١٥/);await page.locator('[name=price]').fill('-1');await page.locator('button[type=submit]').click();assert.equal(await page.locator('[name=price]').getAttribute('aria-invalid'),'true');await page.locator('button[type=reset]').click();assert.equal(await page.locator('.tool-output').isVisible(),false);checks.push({journey:'calculator Arabic digits, error, reset'});
 const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:390,height:844}});const fallback=await nojs.newPage();await fallback.goto(base+'/services/');assert.equal(await fallback.locator('#static-services').isVisible(),true);assert.ok(await fallback.locator('#static-services a').count()>=6);await fallback.locator('a[href="/services/iqama-renewal/"]').last().click();assert.match(await fallback.locator('h1').innerText(),/الإقامة/);checks.push({journey:'no-JavaScript service discovery'});
 const offline=await browser.newPage();await offline.route('**/catalogue.json',r=>r.abort());await offline.goto(base+'/services/');await offline.locator('#catalogue-error').waitFor({state:'visible'});assert.equal(await offline.locator('#static-services').isVisible(),true);checks.push({journey:'catalogue fetch failure fallback'});
 const accessibility=[];
 for(const lang of ['','/en'])for(const route of ['/','/services/','/real-estate/','/branches/1/','/tools/vat-calculator/','/services/start-business/']){await page.goto(base+lang+route);const r=await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze();accessibility.push({route:lang+route,violations:r.violations.map(v=>({id:v.id,impact:v.impact,nodes:v.nodes.map(n=>n.target)}))});}
 const report={base,checks:checks.length,failures,consoleErrors:errors,accessibility};fs.writeFileSync(out+'/browser-test-results.json',JSON.stringify(report,null,2));console.log(JSON.stringify(report,null,2));await browser.close();if(failures.length||errors.length||accessibility.some(x=>x.violations.length))process.exitCode=1;
})().catch(e=>{console.error(e);process.exit(1);});
