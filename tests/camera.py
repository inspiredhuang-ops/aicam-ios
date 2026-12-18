from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--disable-gpu','--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 p=b.new_page(viewport={'width':390,'height':844},locale='zh-CN',has_touch=True)
 errors=[];p.on('pageerror',lambda e: errors.append(str(e)))
 p.on('console',lambda m:print(m.text[:120]) if m.type=='error' else None)
 p.route('http://127.0.0.1:8118/**',lambda r:r.fulfill(path='web/'+(r.request.url.split('8118/')[1].split('#')[0] or 'index.html')))
 p.goto('http://127.0.0.1:8118/#demo',wait_until='domcontentloaded')
 p.set_default_timeout(20000)
 p.wait_for_function('state.liveInitialized')
 js=p.evaluate
 assert js('state._filterPool.length')==6
 c=p.context.new_cdp_session(p)
 def touch(kind,points):
  c.send('Input.dispatchTouchEvent',{'type':'touch'+kind,'touchPoints':[{'x':x,'y':y} for x,y in points]})
 def drag(a,b):
  touch('Start',a);touch('Move',b);touch('End',[])
 drag([(260,330)],[(140,330)])
 assert js('state._poolIndex')==1
 drag([(130,330)],[(260,330)])
 assert js('state._poolIndex')==0
 drag([(210,330)],[(220,220)])
 assert js('state.ev>0&&state._poolIndex===0')
 drag([(155,330),(235,330)],[(115,330),(275,330)])
 assert js('state.zoom>1&&state._poolIndex===0')
 touch('Start',[(210,330)]);p.wait_for_timeout(500)
 assert js('compare&&canvas.style.filter==="none"')
 touch('End',[])
 assert js('!compare')
 assert not p.locator('#lookDrawer').is_visible()
 before=p.locator('.vf-inner').bounding_box()
 p.click('#openLooks')
 assert p.locator('.vf-inner').bounding_box()==before
 js("window.startLook=state.currentFilter")
 for _ in range(5):drag([(265,335)],[(120,335)])
 assert js("feed.page===1&&state._poolIndex===0&&state.currentFilter!==startLook")
 for _ in range(5):drag([(120,335)],[(265,335)])
 assert js("feed.page===0&&state.currentFilter===startLook")
 p.click('#nextSet')
 assert js('feed.page===1')
 rail=p.locator('#lookRail').bounding_box()
 drag([(75,rail['y']+20)],[(245,rail['y']+20)])
 p.wait_for_function('feed.page===0',timeout=4000)
 p.locator('#lookRail button').nth(3).click()
 assert js('state.currentFilter.look==="film"')
 p.click('#btnShutter')
 p.wait_for_selector('#resultView.show')
 assert js('state.photoLibrary.length===1')
 p.click('#rBack')
 p.click('#btnAlbum')
 js("setGalTab('filters');renderFiltersStudio();closeGallery()")
 p.click('#btnSettings');p.wait_for_selector('#settingsView.show');p.click('#setBack')
 print('Gestures, shot, gallery & settings OK',errors,flush=True)
 for w,h in [(320,568),(390,844),(820,1180),(1180,820),(844,390)]:
  p.set_viewport_size(dict(width=w,height=h));p.wait_for_timeout(450)
  for sel in ['#btnShutter','#btnSettings','#lookRail','.vf-inner']:
   r=p.locator(sel).bounding_box()
   assert r['y']>=-1 and r['y']+r['height']<=h+1 and r['x']>=-1 and r['x']+r['width']<=w+1,(w,h,sel,r)
 print('Layouts OK',flush=True)
 p.set_viewport_size(dict(width=390,height=844))
 requests=[]
 def mock(r):
  import json
  body=r.request.post_data_json
  requests.append(body)
  result={'ok':True} if len(body['messages'])==1 else {'scene':'portrait','looks':[dict(id=k,brightness=0,contrast=0,saturate=.1,hueRotate=6,sepia=0) for k in ('silk','film','clear','tide','ink')]}
  r.fulfill(json={'choices':[{'message':{'content':json.dumps(result)}}]},headers={'Access-Control-Allow-Origin':'*'})
 p.route('https://ark.cn-beijing.volces.com/**',mock)
 p.goto('http://127.0.0.1:8118/',wait_until='domcontentloaded')
 p.wait_for_function('state.liveInitialized')
 p.wait_for_timeout(1000)
 js('video.pause()')
 assert not requests
 p.on('dialog',lambda d:d.accept())
 p.click('#btnSettings');p.fill('#setApiKey','mock');p.click('#setSave')
 p.wait_for_function('state.aiConfig.enabled')
 p.click('#setBack')
 p.wait_for_function('state.currentFilter.ai')
 assert js("state.currentFilter.look==='silk' && state.currentFilter.params.hueRotate<=4 && !localStorage.getItem(AI_CONFIG_KEY)")
 assert len(requests)==2
 assert all(r['model']=='doubao-seed-2-1-lite-260915' and r['thinking']['type']=='disabled' for r in requests)
 assert requests[0]['messages'][1]['content'][1]['image_url']['url'].startswith('data:image/jpeg;base64,')
 assert requests[0]['messages'][1]['content'][1]!=requests[1]['messages'][1]['content'][1]
 assert ' ms' in p.locator('#setStatus').text_content()
 js("clearInterval(analysisTimer);lastCall=0;callArk=async()=>{await new Promise(r=>window.finishTest=r);return JSON.stringify({scene:'night',looks:['dusk','film','clear','silk','ink'].map(id=>({id,brightness:0,contrast:0,saturate:0,hueRotate:0,sepia:0}))})};schedulePrefetch(1)")
 p.wait_for_function('!!window.finishTest');js('choose(2);finishTest()');p.wait_for_timeout(300)
 assert js("state.currentFilter.look==='clear' && state._poolScene==='portrait'")
 js("callArk=async()=>'{bad';lastCall=0;buildFilterPool(state.sceneInfo);choose(0,false);schedulePrefetch(1)")
 p.wait_for_timeout(150)
 assert js('!state.currentFilter.ai && state._filterPool.length===6 && status.length>0')
 assert not errors,errors
 print('Fake camera, opt-in, mock model, delayed response and fallback OK')
 js("""async()=>{cancelMatch();clearVision();state.aiConfig.enabled=false;
    window.Capacitor={Plugins:{SceneVision:{classify:async()=>({scene:'portrait'})}}};
    await inspectDevice()}""")
 assert js("semantic==='portrait' && state.currentFilter.look==='silk'")
 js("callArk=async()=>{throw new Error('timeout')};state.aiConfig.enabled=true;lastCall=0;schedulePrefetch(1)")
 p.wait_for_timeout(200)
 assert js("!state.currentFilter.ai && state.currentFilter.look==='silk' && status.length>0")
 assert not errors,errors
 print('Device classifier mock and timeout OK')
 js("""()=>{
    window.before=state.currentFilter;window.testCount=0;
    state.aiConfig.rapid=true;lastCall=0;
    callArk=async()=>{testCount++;await new Promise(r=>setTimeout(r,350));
      return JSON.stringify({scene:'night',looks:['dusk','film','clear','tide','ink'].map(id=>({id,brightness:0,contrast:0,saturate:0,hueRotate:0,sepia:0}))})};
    window.originalCrop=cropFrame;
    cropFrame=()=>document.createElement('canvas');
    state._filterScene.blocks=undefined;schedulePrefetch(1);
 }""")
 p.wait_for_function('pending!==null')
 js('choose(0)')
 p.wait_for_function('pending===null')
 assert js("state.currentFilter===before && state._filterPool[0]===before && state._filterPool[1].ai && state._filterPool[5].look==='raw'")
 js('schedulePrefetch(1)')
 p.wait_for_timeout(300)
 assert js('testCount===1')
 js("""()=>{cancelMatch();lastCall=0;schedulePrefetch(1)}""")
 p.wait_for_function('pending!==null')
 js("""()=>{window.oldPool=state._filterPool;cropFrame=()=>{const c=document.createElement('canvas');const g=c.getContext('2d');g.fillStyle='white';g.fillRect(0,0,c.width,c.height);return c}}""")
 p.wait_for_function('pending===null')
 assert js("state._filterPool===oldPool")
 js("cancelMatch();cropFrame=originalCrop")
 assert not errors,errors
 print('Rapid mode lock, rate limit, stale frame OK')

 js("""()=>{
    state.aiConfig.enabled=false;cancelMatch();clearVision();
    const scene={brightness:.49,contrast:.32,saturation:.23,scene:'portrait'};
    const fresh={scene:'portrait',looks:['朝露','栗色','雨后','海盐','银幕'].map((name,i)=>({
      name,brightness:.9+i*.049,contrast:1.15-i*.06,saturate:1.4-i*.15,sepia:i*.06,hueRotate:15-i*5,grayscale:i===4?.92:0}))};
    window.grades=fresh;
    window.custom=decodeLooks(JSON.stringify(fresh),scene);
    buildFilterPool(scene);choose(0,false);
 }""")
 assert js("custom[0].name==='朝露'&&custom[0].params.hueRotate===4&&custom[0].params.saturate<=1.13&&custom[5].look==='raw'")
 assert js("""()=>{try{decodeLooks(JSON.stringify({...grades,looks:Array(5).fill(grades.looks[0])}),state._filterScene);return false}catch{return true}}""")
 stats=js("""()=>{
    const seen=new Set(),past=[];
    for(let i=0;i<60;i++){
        const page=makePage();cachePage(++feed.page,page);past.push(page);
        for(const f of page.slice(0,5)){
            if(!axes.every(k=>Number.isFinite(f.params[k]))||Math.abs(f.params.hueRotate)>4)throw Error('invalid portrait');
            seen.add(buildFilter(f));
        }
    }
    return [seen.size,feed.pages.size,catalogue.length]
 }""")
 print('Unique CSS looks / cached pages / recipes',stats)
 assert stats[0]>=295 and stats[1]<=26 and stats[2]==256
 js("""()=>{
    state.aiConfig.enabled=true;state.aiConfig.rapid=true;
    buildFilterPool({scene:'landscape',brightness:.55,contrast:.4,saturation:.18});choose(0,false);
    cropFrame=()=>document.createElement('canvas');lastCall=0;
    callArk=async()=>JSON.stringify(grades);window.originalFirst=state.currentFilter;
    schedulePrefetch(1,true)
 }""")
 p.wait_for_function('feed.pages.has(1)')
 assert js("state.currentFilter===originalFirst&&feed.pages.get(1)[0].name==='朝露'")
 js("cancelMatch();cropFrame=originalCrop")
 assert not errors,errors
 print('Generated cloud grades, duplicates, paging and portrait limits OK')
 assert js("""async()=>{
    const count=state.userPrefs.count;
    nativeSaveImage=async()=>true;
    await savePhotoDataUrl('sample',null,{filterParams:custom[0].params,scene:'portrait'});
    return state.userPrefs.count>count;
 }""")
 assert not errors,errors
 print('Native save preference mock OK')
