"""Run the camera pipeline with a local video stream driven by two bundled photos."""
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--disable-gpu','--no-sandbox'])
 p=b.new_page(viewport={'width':390,'height':844},has_touch=True,locale='zh-CN')
 p.set_default_timeout(12000)
 errors=[];blocked=[]
 p.on('pageerror',lambda e: errors.append(str(e)))
 def handle(r):
  if r.request.url.startswith('http://127.0.0.1:8118/'):
   r.fulfill(path='web/'+(r.request.url.split('8118/')[1].split('#')[0] or 'index.html'))
  else:
   blocked.append(r.request.resource_type);r.abort()
 p.route('http://**/*',handle);p.route('https://**/*',handle)
 p.add_init_script("""window.testCam=document.createElement('canvas');
 testCam.width=720;testCam.height=960;
 window.setSample=async name=>{
     const image=new Image();image.src='assets/land-'+name+'.jpg';await image.decode();
     const g=testCam.getContext('2d');
     const scale=Math.max(testCam.width/image.width,testCam.height/image.height);
     g.drawImage(image,(testCam.width-image.width*scale)*.5,(testCam.height-image.height*scale)*.5,image.width*scale,image.height*scale);
 };
 window.camCalls=[];
 setInterval(()=>{const g=testCam.getContext('2d');g.fillStyle=Date.now()%2?'#fff':'#000';g.fillRect(0,0,10,10)},110);
 Object.defineProperty(navigator,'mediaDevices',{value:{getUserMedia:async c=>{
     camCalls.push(c.video.facingMode.ideal);
     if(camCalls.length===1)await setSample('lake');
     return testCam.captureStream(12)
 }}})""")
 p.goto("http://127.0.0.1:8118/",wait_until="domcontentloaded")
 js=p.evaluate
 p.wait_for_function('state.liveInitialized && !state.demo')
 print('First look',js('[state._poolScene,state.currentFilter.name]'))
 assert js('state._poolScene==="landscape"')
 js("setSample('night')")
 p.wait_for_function("state._poolScene==='night'")
 print('Night',js('state.currentFilter.name'))
 p.tap("#openLooks")
 p.locator('#lookRail button').nth(1).tap()
 js("window.pinned=state.currentFilter;setSample('lake')")
 p.wait_for_function("state._poolScene==='landscape'")
 assert js('state.currentFilter===pinned')
 p.tap('#matchMode')
 assert js('!state._userTookControl')
 p.tap('#btnFlip')
 p.wait_for_function('state.liveInitialized&&state.facing==="front"')
 assert js("camCalls.join(',')==='environment,user'")
 print('Pinned selection, return to automatic and front camera requested')
 p.tap('#btnShutter')
 p.wait_for_selector('#resultView.show')
 p.tap('#rBack')
 p.tap('[data-mode=video]')
 p.wait_for_function('state.mode==="video"&&state.liveInitialized')
 p.tap("#btnShutter")
 p.wait_for_function('state.recording')
 p.wait_for_timeout(1500)
 p.tap('#btnShutter')
 p.wait_for_function('!!state.capturedVideo')
 result=js('async()=>{const r=await fetch(state.capturedVideo);const x=await r.blob();return [x.type,x.size]}')
 print('Recorded stream',result)
 assert result[1]>100
 assert not blocked and not errors,(blocked,errors)
 print('No network requests to third parties')
 b.close()
