"""Mobile WebKit: camera denial, crop, scroll, JPEG output and Photos bridge errors."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.webkit.launch()
 p=b.new_page(viewport={'width':390,'height':844},locale='zh-CN',has_touch=True,is_mobile=True,device_scale_factor=1)
 p.set_default_timeout(12000)
 errors=[];blocked=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 def handle(r):
  if r.request.url.startswith('http://127.0.0.1:8118/'):
   r.fulfill(path='web/'+(r.request.url.split('8118/')[1].split('#')[0] or 'index.html'))
  else:
   blocked.append(r.request.resource_type);r.abort()
 p.route('http://**/*',handle);p.route('https://**/*',handle)
 p.add_init_script("""Object.defineProperty(navigator,'mediaDevices',{value:{getUserMedia:async()=>{throw new DOMException('Denied','NotAllowedError')}}})""")
 p.goto("http://127.0.0.1:8118/",wait_until="domcontentloaded")
 js=p.evaluate
 p.wait_for_selector('#permModal.show')
 print('WebKit',b.version,'permission screen OK')
 p.tap('#permDemo');p.wait_for_function('state.liveInitialized');p.wait_for_timeout(500)
 print('style',js('[state.currentFilter.name,canvasFilterSupported(),state.facing]'))
 p.tap('#openLooks')
 p.tap('#nextSet')
 assert js('feed.page===1')
 p.tap('#matchMode')
 p.wait_for_function("feed.page===0")
 for ratio in ['4-3','1-1','16-9','full','4-3']:
  p.tap('#btnRatio')
  p.tap('.ratio-opt[data-ratio="'+ratio+'"]')
  p.wait_for_function('state.ratio==="'+ratio+'"');p.wait_for_timeout(950)
  dims=js("()=>{const c=cropFrame();return [viewfinder.clientWidth,viewfinder.clientHeight,c.width,c.height]}")
  print(ratio,dims,js('[state.ratio,window.scrollY,appEl.scrollTop,viewfinder.getBoundingClientRect().y,document.querySelector(".top-bar").getBoundingClientRect().y,appEl.getBoundingClientRect().y]'))
  assert js('appEl.scrollTop===0 && document.querySelector(".top-bar").getBoundingClientRect().y>=0')
  expected={'4-3':3/4,'1-1':1,'16-9':16/9,'full':390/844}[ratio]
  assert abs(dims[2]/dims[3]-expected)<.005
  assert abs(dims[0]/dims[1]-dims[2]/dims[3])<.004
 p.tap('#btnFlip');p.wait_for_function('state.facing==="front"')
 p.tap('#btnFlip');p.wait_for_function('state.facing==="back"')
 print('front/back in demo OK',js('state.facing'))
 if not p.locator('#lookRail').is_visible():p.tap('#openLooks')
 p.locator('#lookRail button').nth(4).tap()
 p.wait_for_timeout(480)
 print('chosen',js('[state.currentFilter.look,appEl.scrollTop,document.querySelector(".top-bar").getBoundingClientRect().y]'))
 assert js('state.currentFilter.look==="ink"&&appEl.scrollTop===0')
 p.tap('#btnShutter')
 p.wait_for_selector('#resultView.show')
 p.wait_for_timeout(900)
 print('photo',js("[state.photoLibrary.length,state.photoLibrary[0]?.baked,state.captured?.length,appEl.scrollTop,document.getElementById('resultView').getBoundingClientRect().y]"))
 p.wait_for_function('state.photoLibrary[0].baked')
 assert js('document.getElementById("resultView").getBoundingClientRect().y===0')
 assert js('document.querySelector("#btnAlbum img").src===state.photoLibrary[0].data')
 js("""()=>{
    window.modes=[];window.output=[];window.huds=[];
    const hud=showSaveResult;showSaveResult=(...a)=>{huds.push(a);return hud(...a)};
    window.Capacitor={isNativePlatform:()=>true,Plugins:{
        Filesystem:{writeFile:async o=>{output.push('data:image/jpeg;base64,'+o.data)},getUri:async()=>({uri:'file:///mock-image.jpg'})},
        Media:{savePhoto:async()=>{const mode=modes.shift();if(mode==='deny')throw Object.assign(new Error('permission'),{code:'accessDenied'});return {identifier:'ok'}}}}};
    window.metrics=async url=>{
       const im=new Image();im.src=url;await im.decode();
       const c=document.createElement('canvas');c.width=64;c.height=64;
       const g=c.getContext('2d');g.drawImage(im,0,0,64,64);
       const arr=g.getImageData(0,0,64,64).data;let chroma=0,avg=0;
       for(let i=0;i<arr.length;i+=4){chroma+=Math.abs(arr[i]-arr[i+2]);avg+=arr[i+1];}
       return [im.width,im.height,Math.round(chroma/4096*100)/100,Math.round(avg/4096)];
    }
 }""")
 for scenario,kind,writes in [(['deny','deny'],'failed',1),(['ok','deny'],'partial',2),(['ok','ok'],'saved',2)]:
  js("a=>{modes=a;huds=[];output=[];window.prevLikes=state.userPrefs.count}",scenario)
  p.tap('#rSave')
  p.wait_for_function('huds.length>0')
  print('mock saves',scenario,js('[output.length,huds,state.userPrefs.count-prevLikes]'))
  assert p.locator('#successHud').get_attribute('data-kind')==kind
  assert js('output.length')==writes
  assert js('state.userPrefs.count>prevLikes')==(kind!='failed')
 colors=js("async()=>await Promise.all([state.captured,state.photoLibrary[0].data,...output].map(metrics))")
 print('Source, gallery, saved grade and original [w,h,mean |R-B|,mean green]',colors)
 raw,album,grade,copy=colors
 assert raw==copy and raw[2]>20
 assert album[2]<1 and grade[2]<1 and grade[3]>25
 assert all(pair[:2]==raw[:2] for pair in colors)
 js("()=>{window.modes=['deny'];window.output=[];window.huds=[];window.prevLikes=state.userPrefs.count}")
 p.tap('#rBack')
 p.tap('#btnAlbum')
 p.locator('#photoGrid .photo-cell').first.tap()
 js('window.prevLikes=state.userPrefs.count')
 p.tap('#pdSave')
 p.wait_for_function('huds.length>0')
 assert p.locator('#successHud').get_attribute('data-kind')=='failed'
 assert js('output.length===1 && state.userPrefs.count===prevLikes')
 assert not errors and not blocked,(errors,blocked)
 print('WebKit checks passed')
 b.close()
