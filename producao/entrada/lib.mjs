import c from '@sparticuz/chromium';import {chromium} from 'playwright-core';import fs from 'fs';import {spawn} from 'child_process';
const N=new URL('./node_modules/',import.meta.url).pathname;
const css=[400,600,700,800].map(w=>`@font-face{font-family:Sora;font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(N+`@fontsource/sora/files/sora-latin-${w}-normal.woff2`).toString('base64')})}`).join('');
export const launch=async()=>chromium.launch({executablePath:await c.executablePath(),args:c.args,headless:true});
export const fonts=async p=>{await p.route(/fonts\.googleapis\.com/,r=>r.fulfill({contentType:'text/css',body:css}));await p.route(/facebook/,r=>r.abort())};
export async function php(raiz,porta,env={}){fs.writeFileSync(`/tmp/r${porta}.php`,`<?php $r='${raiz}';$u=parse_url($_SERVER['REQUEST_URI'],PHP_URL_PATH);if(substr($u,-1)==='/'){foreach(['index.php','index.html'] as $i)if(is_file($r.$u.$i)){$_SERVER['SCRIPT_NAME']=$u.$i;if($i==='index.html'){readfile($r.$u.$i);return true;}require $r.$u.$i;return true;}}return false;`);
 const s=spawn('php',['-S','127.0.0.1:'+porta,'-t',raiz,`/tmp/r${porta}.php`],{env:{...process.env,PHP_CLI_SERVER_WORKERS:'6',...env},stdio:'ignore'});await new Promise(r=>setTimeout(r,900));return s}
export const UAS={iosZap:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 [WAiOS/2.26.42]',
 ios:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1',
 iosApp:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148',
 andZap:'Mozilla/5.0 (Linux; Android 14; SM-A155M Build/UP1A; wv) AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/143.0.0.0 Mobile Safari/537.36 WA4A/2.26.42.74',
 and:'Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36',
 pc:'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36'};
export async function cel(b,ua,{icone=false,w=390,h=760,extra}={}){const c=await b.newContext({userAgent:UAS[ua],viewport:{width:w,height:h},deviceScaleFactor:2,hasTouch:ua!=='pc',isMobile:ua!=='pc',locale:'pt-BR',timezoneId:'America/Fortaleza',acceptDownloads:true});
 if(icone)await c.addInitScript(()=>Object.defineProperty(navigator,'standalone',{get:()=>true}));if(extra)await c.addInitScript(extra);
 const p=await c.newPage();await fonts(p);p.erros=[];p.on('pageerror',e=>p.erros.push(e.message));return p}
