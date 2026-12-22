// Exercise the compiled UI with upstream sample saves. No user saves are accessed.
const { chromium } = require(process.env.CODEX_NODE_MODULES + '/playwright');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const output = path.join(root, 'verification');
fs.mkdirSync(output, {recursive:true});
const server = http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost');
  const relative = decodeURIComponent(url.pathname).replace(/^\/+/, '');
  const base = /^(test|databases)\//.test(relative) ? root : path.join(root,'target/dist');
  const file = path.resolve(base, relative || 'index.html');
  if (!file.startsWith(base + path.sep)) {res.writeHead(403).end(); return;}
  try {
    const mime = {'.html':'text/html','.js':'application/javascript','.wasm':'application/wasm','.css':'text/css'};
    const bytes=fs.readFileSync(file);
    res.writeHead(200, {'Content-Type':mime[path.extname(file)] || 'application/octet-stream'});
    res.end(bytes);
  } catch {res.writeHead(404).end();}
});
(async () => {
  await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
  const browser = await chromium.launch({headless:true,channel:'msedge'});
  const results=[];
  try {
    for (const fixture of ['ME1Save.MassEffectSave','ME1LeSave.pcsav','ME2Save.pcsav','ME2LeSave.pcsav','ME3Save.pcsav']) {
      const page = await browser.newPage({viewport:{width:1200,height:800}});
      const errors=[];
      page.on('pageerror', e => errors.push(e.message));
      await page.addInitScript(({fixture}) => {
        window.__saved=null;
        window.rpc={notify(){}, async call(method,params){
          const getFile=async(file)=>{
            const bytes=new Uint8Array(await (await fetch('/'+file.replaceAll('\\','/'))).arrayBuffer());
            let raw=''; for(const byte of bytes) raw+=String.fromCharCode(byte);
            return {path:file,file:{unencoded_size:bytes.length,base64:btoa(raw)}};
          };
          switch(method){
            case 'open_command_line_save': return getFile('test/'+fixture);
            case 'open_save': return getFile('test/'+fixture);
            case 'reload_save': return window.__saved || getFile(params);
            case 'load_database': return getFile(params);
            case 'save_save_dialog': return 'verification/'+fixture;
            case 'save_file': window.__saved=params; return null;
            case 'check_for_update': return null;
            default: throw Error('Unexpected RPC '+method);
          }
        }};
      }, {fixture});
      await page.goto(`http://127.0.0.1:${server.address().port}/`);
      await page.getByText('常规',{exact:true}).first().waitFor();
      await page.getByRole('button',{name:'保存',exact:true}).waitFor();
      await page.screenshot({path:path.join(output,fixture+'.png')});
      assert.match(await page.locator('body').innerText(),/楷模/);
      const label=page.locator('label').filter({hasText:/星币/}).first();
      const input=label.locator('input');
      await input.fill('123456');
      await input.blur();
      await page.getByRole('button',{name:'保存',exact:true}).click();
      await page.waitForFunction(()=>window.__saved!==null);
      const saved=await page.evaluate(()=>window.__saved);
      fs.writeFileSync(path.join(output,fixture),Buffer.from(saved.file.base64,'base64'));
      await page.getByRole('button',{name:'重新载入',exact:true}).click();
      await page.waitForFunction(()=>[...document.querySelectorAll('label')].some(l=>l.textContent.includes('星币')&&l.querySelector('input')?.value==='123456'));
      await page.getByText('剧情',{exact:true}).click();
      await page.waitForTimeout(350);
      const plotText=await page.locator('body').innerText();
      assert.match(plotText,/主角|船员|常规/);
      assert.ok(!plotText.includes('Loading database...'));
      await page.screenshot({path:path.join(output,fixture+'-plot.png')});
      if(fixture==='ME1LeSave.pcsav'){
        await page.getByText('背包',{exact:true}).first().click();
        await page.waitForTimeout(250);
        assert.match(await page.locator('body').innerText(),/装备|背包/);
        await page.screenshot({path:path.join(output,'inventory.png')});
      }
      assert.deepEqual(errors,[]);
      results.push({fixture,opened:true,creditsEdited:123456,savedBytes:saved.file.unencoded_size,reloaded:true,plotLoaded:true,jsErrors:errors});
      await page.close();
    }
    fs.writeFileSync(path.join(output,'smoke-results.json'),JSON.stringify(results,null,2));
    console.log(JSON.stringify(results,null,2));
  } finally {await browser.close();server.close();}
})().catch(e=>{console.error(e);server.close();process.exitCode=1;});
