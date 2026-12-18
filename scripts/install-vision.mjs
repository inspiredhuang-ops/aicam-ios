// Capacitor 7 generates the native project in CI. Use its existing Swift target.
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
const root=process.argv[2]||'ios/App/App';
const app=join(root,'AppDelegate.swift'),board=join(root,'Base.lproj/Main.storyboard');
const marker='// TikCam native scene classifier';
const source=readFileSync(app,'utf8').split(marker)[0].trimEnd();
const storyboard=readFileSync(board,'utf8');
const original='customClass="CAPBridgeViewController" customModule="Capacitor"';
const controller='customClass="TikCamBridgeController"';
if(!storyboard.includes(original)&&!storyboard.includes(controller))throw Error('Check Capacitor controller template');
const swift=readFileSync(new URL('./SceneVision.swift',import.meta.url),'utf8');
writeFileSync(app,source+'\n\n'+marker+'\n'+swift);
writeFileSync(board,storyboard.replace(original,controller));
